import json
import shutil
import subprocess
import sys
from pathlib import Path
from unittest.mock import Mock

import pytest

import main
from services.open_library_api import OpenLibraryAPI, OpenLibraryError

PROJECT = Path(main.__file__).resolve().parent

FOUND = {
    "id": "OL1W", "title": "Clean Code", "authors": ["Robert C. Martin"],
    "publication_year": 2008, "subjects": ["Software"],
}


@pytest.fixture
def run(manager, monkeypatch, capsys):
    """Type the answers into the menu, then exit. Returns everything printed."""
    def type_answers(*answers, api=None):
        waiting = iter([*answers, "10"])
        monkeypatch.setattr("builtins.input", lambda prompt="": print(prompt) or next(waiting))
        main.run_menu(manager, api or Mock(spec=OpenLibraryAPI))
        assert list(waiting) == [], "the menu closed before using every answer"
        return capsys.readouterr().out
    return type_answers


def fake_api(**behaviour):
    api = Mock(spec=OpenLibraryAPI)
    api.search_by_title.configure_mock(**behaviour)
    return api


def test_option_1_adds_a_search_result(run, manager):
    output = run("1", "clean code", "1", api=fake_api(return_value=[FOUND]))

    assert "1. Clean Code | Authors: Robert C. Martin | Year: 2008" in output
    assert "Book added successfully" in output
    assert manager.books["OL1W"].subjects == ["Software"]
    assert manager.books["OL1W"].status == "Want to Read"


@pytest.mark.parametrize("choice, message", [
    ("0", ""), ("2", "Invalid choice."), ("-1", "Invalid choice."), ("x", "Please enter a number."),
])
def test_option_1_other_choices_add_nothing(run, manager, choice, message):
    assert message in run("1", "clean code", choice, api=fake_api(return_value=[FOUND]))
    assert len(manager.books) == 3


def test_option_1_no_match_and_network_failure(run):
    assert "No books found." in run("1", "zzz", api=fake_api(return_value=[]))

    output = run("1", "clean code", api=fake_api(side_effect=OpenLibraryError("Service is down")))
    assert "Service is down" in output
    assert "No books found." not in output


def test_option_2_searches_saved_books(run):
    assert "Title: Apple" in run("2", "app")
    assert "No books found." in run("2", "zzz")


def test_option_3_adds_a_book(run, manager):
    output = run("3", "new", "Title", "A, B", "2001", "X,Y", "reading", "4.5", "Nice")

    assert "Book added successfully" in output
    assert manager.books["new"].to_dict() == {
        "id": "new", "title": "Title", "authors": ["A", "B"], "publication_year": 2001,
        "subjects": ["X", "Y"], "status": "Reading", "rating": 4.5, "notes": "Nice",
    }


def test_option_3_asks_again_after_invalid_answers(run, manager):
    run("3", "", "new", " ", "Title", "", "soon", "", "", "Finished", "", "ten", "9", "", "")

    book = manager.books["new"]
    assert (book.publication_year, book.status, book.rating) == (None, "Want to Read", None)


def test_option_3_refuses_a_repeated_id_at_once(run):
    assert "Book already added" in run("3", "a")


def test_option_4_lists_books(run, manager):
    assert "ID: c | Title: Cherry | Authors: Author | Year: - | Status: Want to Read | Rating: -" in run("4")
    manager.books.clear()
    assert "No books found." in run("4")


def test_option_5_filters(run):
    output = run("5", "completed", "abc", "5")

    assert "must be a number" in output
    assert "ID: b" in output
    assert "ID: a" not in output


@pytest.mark.parametrize("choice, order", [("1", "bac"), ("2", "cba"), ("3", "abc")])
def test_option_6_sorts(run, manager, choice, order):
    manager.books["c"].publication_year = 1950
    manager.books["b"].rating = 3
    lines = [line for line in run("6", choice).splitlines() if line.startswith("ID: ")]

    assert "".join(line[4] for line in lines) == order


@pytest.mark.parametrize("choice, value, field, stored", [
    ("1", "reading", "status", "Reading"),
    ("2", "3.5", "rating", 3.5),
    ("2", "", "rating", None),
    ("3", "Good", "notes", "Good"),
])
def test_option_7_updates(run, manager, choice, value, field, stored):
    assert "Book updated successfully" in run("7", " a ", choice, value)
    assert getattr(manager.books["a"], field) == stored


def test_option_7_refuses_invalid_answers(run, manager):
    assert "Book not found." in run("7", "zzz")
    assert "Invalid choice." in run("7", "a", "4")
    assert "The status must be one of" in run("7", "a", "1", "Finished")
    assert "The rating must be a number" in run("7", "a", "2", "11")
    assert (manager.books["a"].status, manager.books["a"].rating) == ("Completed", 4)


def test_option_8_deletes(run, manager):
    assert "Book not found" in run("8", "zzz")
    assert "Book deleted successfully" in run("8", "a")
    assert "a" not in manager.books


def test_option_9_shows_statistics(run, manager):
    output = run("9")
    assert "Total books: 3" in output
    assert "Average rating: 4.50" in output
    assert "Most common subjects: Python (2), Food (1)" in output
    assert "Apple | Rating: 5" in output

    manager.books.clear()
    assert "no rated books yet" in run("9")


def test_option_10_and_unknown_options(run):
    output = run("", "11", "abc")

    assert output.count("Invalid choice.") == 3
    assert "Goodbye!" in output


@pytest.fixture
def real_app(tmp_path):
    """A copy of the application, started as a real program from another folder."""
    app = tmp_path / "app"
    app.mkdir()
    shutil.copy(PROJECT / "main.py", app)
    for folder in ("models", "services"):
        shutil.copytree(PROJECT / folder, app / folder)

    def start(typed):
        result = subprocess.run(
            [sys.executable, str(app / "main.py")], input=typed.encode(), cwd=tmp_path,
            capture_output=True, timeout=30,
        )
        assert b"Traceback" not in result.stderr
        return result.returncode, result.stdout.decode(errors="replace")

    start.data = app / "data" / "books.json"
    return start


def test_real_program_keeps_books_between_runs(real_app):
    code, output = real_app("3\nid1\nTitle\nA\n2001\nS\n\n4\n\n10\n")
    assert (code, "Book added successfully" in output) == (0, True)
    assert list(json.loads(real_app.data.read_text())["books"]) == ["id1"]

    code, output = real_app("7\nid1\n1\nCompleted\n5\ncompleted\n4\n9\n8\nid1\n4\n10\n")
    assert code == 0
    for expected in ("Book updated successfully", "ID: id1", "Average rating: 4.00",
                     "Book deleted successfully", "No books found.", "Goodbye!"):
        assert expected in output


def test_real_program_survives_a_damaged_library_and_closed_input(real_app):
    real_app.data.parent.mkdir()
    real_app.data.write_text("{bad")

    code, output = real_app("4\n")

    assert code == 0
    assert "Warning:" in output
    assert "Goodbye!" in output


def test_real_program_does_not_start_over_an_unreadable_library(real_app):
    real_app.data.mkdir(parents=True)

    code, output = real_app("10\n")

    assert code == 1
    assert "not overwritten" in output
