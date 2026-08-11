from services.open_library_api import OpenLibraryAPI


def test_search_by_title():
    api = OpenLibraryAPI()

    results = api.search_by_title("Clean Code")

    assert isinstance(results, list)
    assert len(results) > 0

    first_book = results[0]

    assert isinstance(first_book, dict)

    assert "id" in first_book
    assert "title" in first_book
    assert "authors" in first_book
    assert "publication_year" in first_book
    assert "subjects" in first_book