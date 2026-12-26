from unittest.mock import Mock, patch

import pytest
import requests

from services.open_library_api import OpenLibraryAPI, OpenLibraryError

CLEAN_CODE = {
    "key": "/works/OL17618370W",
    "title": "Clean Code",
    "author_name": ["Robert C. Martin"],
    "first_publish_year": 2008,
    "subject": ["Agile software development", "Computer software"],
}


def search(data=None, status=200, error=None, bad_json=False, title="Clean Code"):
    """Run a search against a fake answer. Returns the results and the mocked requests.get."""
    response = Mock(status_code=status)
    if status >= 400:
        response.raise_for_status.side_effect = requests.exceptions.HTTPError(response=response)
    if bad_json:
        response.json.side_effect = requests.exceptions.JSONDecodeError("bad", "<html>", 0)
    else:
        response.json.return_value = data

    with patch("services.open_library_api.requests.get", return_value=response, side_effect=error) as get:
        return OpenLibraryAPI().search_by_title(title), get


def test_search_by_title():
    results, get = search({"docs": [CLEAN_CODE]}, title=" Clean Code ")

    assert results == [{
        "id": "OL17618370W",
        "title": "Clean Code",
        "authors": ["Robert C. Martin"],
        "publication_year": 2008,
        "subjects": ["Agile software development", "Computer software"],
    }]
    sent = get.call_args.kwargs
    assert sent["params"]["title"] == "Clean Code"
    # Open Library leaves subjects out unless they are requested.
    assert "subject" in sent["params"]["fields"].split(",")
    assert sent["timeout"] > 0


def test_no_match_is_an_empty_list():
    assert search({"docs": []})[0] == []


def test_blank_title_sends_no_request():
    results, get = search({"docs": [CLEAN_CODE]}, title="  ")

    assert results == []
    get.assert_not_called()


def test_missing_and_wrong_fields_get_safe_values():
    docs = [
        {"key": "/works/OL1W"},
        {"key": "/works/OL2W", "title": None, "author_name": None, "first_publish_year": "x", "subject": 5},
    ]
    results, _ = search({"docs": docs})

    for result in results:
        assert result["title"] == "Unknown title"
        assert (result["authors"], result["publication_year"], result["subjects"]) == ([], None, [])


def test_results_without_an_id_are_skipped():
    docs = [{"title": "No key"}, {"key": None}, {"key": "/works/"}, "text", CLEAN_CODE]

    assert [result["id"] for result in search({"docs": docs})[0]] == ["OL17618370W"]


def test_results_and_subjects_are_limited():
    docs = [
        {**CLEAN_CODE, "key": f"/works/OL{number}W", "subject": [f"S{n}" for n in range(50)]}
        for number in range(15)
    ]
    results, _ = search({"docs": docs})

    assert len(results) == 10
    assert len(results[0]["subjects"]) == 10


@pytest.mark.parametrize("answer, message", [
    ({"error": requests.exceptions.ReadTimeout()}, "too long"),
    ({"error": requests.exceptions.ConnectTimeout()}, "too long"),
    ({"error": requests.exceptions.ConnectionError()}, "internet connection"),
    ({"status": 429}, "Too many searches"),
    ({"status": 503}, "error 503"),
    ({"status": 404}, "error 404"),
    ({"bad_json": True}, "could not be read"),
    ({"data": None}, "could not be read"),
    ({"data": []}, "could not be read"),
    ({"data": {}}, "could not be read"),
    ({"data": {"docs": None}}, "could not be read"),
])
def test_failures_raise_a_clear_error(answer, message):
    with pytest.raises(OpenLibraryError, match=message):
        search(**answer)
