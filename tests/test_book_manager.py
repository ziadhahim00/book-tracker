import pytest

from models.Book import Book
from services.Book_manager import BookManager


def ids(books):
    return [book.id for book in books]


def reload(manager):
    fresh = BookManager(manager.file_path)
    fresh.load_books()
    return fresh


def test_add_book(tmp_path):
    file_path = tmp_path / "books.json"

    file_path.write_text('{"books": {}}')

    manager = BookManager(str(file_path))
    manager.load_books()

    book = Book(
        "1",
        "Python",
        ["Author"],
        2024,
        ["Programming"],
        "Want to Read",
        None,
        ""
    )

    success, message = manager.add_book(book)

    assert success is True
    assert "1" in manager.books
    assert "1" in reload(manager).books


def test_add_refuses_a_repeated_id(manager, make_book):
    assert manager.add_book(make_book(" a ", title="Other")) == (False, "Book already added")
    assert manager.books["a"].title == "banana"


@pytest.mark.parametrize("changes", [
    {"title": " "}, {"rating": 6}, {"status": "Finished"}, {"publication_year": "soon"},
])
def test_add_refuses_invalid_books(manager, make_book, changes):
    success, message = manager.add_book(make_book("new", **changes))

    assert success is False
    assert message
    assert "new" not in reload(manager).books


@pytest.mark.parametrize("field, value, stored", [
    ("title", "New", "New"),
    ("authors", ["X", "Y"], ["X", "Y"]),
    ("publication_year", 2001, 2001),
    ("subjects", ["S"], ["S"]),
    ("status", "reading", "Reading"),
    ("rating", 3.5, 3.5),
    ("rating", None, None),
    ("notes", "Good", "Good"),
])
def test_update_changes_and_saves_only_that_field(manager, field, value, stored):
    expected = {**manager.books["a"].to_dict(), field: stored}

    assert manager.update_book("a", {field: value}) == (True, "Book updated successfully")
    assert reload(manager).books["a"].to_dict() == expected


@pytest.mark.parametrize("updates", [
    {},
    {"id": "z"},
    {"colour": "red"},
    {"rating": 6},
    {"title": "New", "status": "Finished"},
])
def test_refused_update_changes_nothing(manager, updates):
    before = manager.books["a"].to_dict()

    assert manager.update_book("a", updates)[0] is False
    assert manager.books["a"].to_dict() == before
    assert reload(manager).books["a"].to_dict() == before


def test_update_and_delete_unknown_book(manager):
    assert manager.update_book("missing", {"rating": 1}) == (False, "Book not found")
    assert manager.delete_book("missing") == (False, "Book not found")


def test_delete_book(manager):
    assert manager.delete_book("a") == (True, "Book deleted successfully")
    assert list(reload(manager).books) == ["b", "c"]


@pytest.mark.parametrize("status, min_rating, expected", [
    (None, None, ["a", "b", "c"]),
    ("completed ", None, ["a", "b"]),
    ("Reading", None, []),
    (None, 5, ["b"]),
    (None, 4, ["a", "b"]),
    (None, 0, ["a", "b"]),
    ("Completed", 4.5, ["b"]),
    ("Want to Read", 1, []),
])
def test_filter_books(manager, status, min_rating, expected):
    assert ids(manager.filter_books(status, min_rating)) == expected


@pytest.mark.parametrize("key, reverse, expected", [
    ("title", False, ["b", "a", "c"]),
    ("title", True, ["c", "a", "b"]),
    ("publication_year", False, ["b", "a", "c"]),
    ("publication_year", True, ["a", "b", "c"]),
    ("rating", False, ["a", "b", "c"]),
    ("rating", True, ["b", "a", "c"]),
])
def test_sort_books_puts_missing_values_last(manager, key, reverse, expected):
    assert ids(manager.sort_books(key, reverse)) == expected


@pytest.mark.parametrize("keyword, expected", [("APPLE ", ["b"]), ("an", ["a"]), ("zzz", [])])
def test_search_books(manager, keyword, expected):
    assert ids(manager.search_books(keyword)) == expected


def test_statistics(manager):
    statistics = manager.show_statistics()

    assert statistics["total_books"] == 3
    assert statistics["status_count"] == {"Completed": 2, "Want to Read": 1}
    assert statistics["average_rating"] == 4.5
    assert statistics["subject_counts"] == {"Food": 1, "Python": 2}
    assert statistics["most_common_subjects"] == [("Python", 2), ("Food", 1)]
    assert ids(statistics["top_rated_books"]) == ["b", "a"]


def test_statistics_lists_are_limited_to_five(manager, make_book):
    for number in range(7):
        manager.add_book(make_book(str(number), rating=1, subjects=[f"Subject {number}"]))
    statistics = manager.show_statistics()

    assert len(statistics["top_rated_books"]) == 5
    assert len(statistics["most_common_subjects"]) == 5
    assert len(statistics["subject_counts"]) == 9


def test_statistics_of_an_empty_library(tmp_path):
    statistics = BookManager(str(tmp_path / "books.json")).show_statistics()

    assert statistics["total_books"] == 0
    assert statistics["average_rating"] is None
    assert statistics["top_rated_books"] == []
