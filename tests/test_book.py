import json

import pytest

from models.Book import Book


def test_create_book():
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

    assert book.title == "Python"
    assert book.publication_year == 2024


def test_book_survives_a_json_round_trip(make_book):
    book = make_book(title="كتاب", rating=4.5, publication_year=None)

    assert Book.from_dict(json.loads(json.dumps(book.to_dict()))).to_dict() == book.to_dict()


def test_from_dict_fills_missing_optional_fields():
    book = Book.from_dict({"id": "1", "title": "Python"})

    assert (book.authors, book.subjects, book.publication_year) == ([], [], None)
    assert (book.status, book.rating, book.notes) == ("Want to Read", None, "")


def test_from_dict_keeps_older_values_unchanged():
    book = Book.from_dict({"id": "1", "title": "Python", "status": "On hold", "rating": 9})

    assert (book.status, book.rating) == ("On hold", 9)


@pytest.mark.parametrize("data", [
    None,
    [],
    {"id": "1"},
    {"title": "Python"},
    {"id": 1, "title": "Python"},
    {"id": "1", "title": "  "},
    {"id": "1", "title": "Python", "authors": "Author"},
    {"id": "1", "title": "Python", "subjects": [1]},
    {"id": "1", "title": "Python", "publication_year": "2024"},
    {"id": "1", "title": "Python", "rating": "5"},
    {"id": "1", "title": "Python", "rating": True},
    {"id": "1", "title": "Python", "rating": float("nan")},
    {"id": "1", "title": "Python", "status": None},
    {"id": "1", "title": "Python", "notes": 5},
])
def test_from_dict_rejects_unusable_records(data):
    with pytest.raises(ValueError):
        Book.from_dict(data)


@pytest.mark.parametrize("name, value, expected", [
    ("title", "  Python ", "Python"),
    ("authors", "A, B,,A , ", ["A", "B"]),
    ("subjects", "", []),
    ("publication_year", " 2024 ", 2024),
    ("publication_year", "", None),
    ("status", " completed ", "Completed"),
    ("rating", "0", 0.0),
    ("rating", "5", 5.0),
    ("rating", "4.5", 4.5),
    ("rating", "", None),
    ("notes", " good ", "good"),
])
def test_clean_field_accepts_valid_values(name, value, expected):
    assert Book.clean_field(name, value) == expected


@pytest.mark.parametrize("name, value", [
    ("id", " "),
    ("title", ""),
    ("title", None),
    ("authors", 5),
    ("authors", [None]),
    ("publication_year", "abc"),
    ("publication_year", "2024.5"),
    ("publication_year", 2024.5),
    ("publication_year", "0"),
    ("publication_year", "9999"),
    ("status", ""),
    ("status", "Finished"),
    ("rating", "abc"),
    ("rating", "-0.1"),
    ("rating", "5.1"),
    ("rating", "nan"),
    ("rating", "inf"),
    ("rating", True),
    ("notes", None),
    ("colour", "red"),
])
def test_clean_field_rejects_invalid_values(name, value):
    with pytest.raises(ValueError):
        Book.clean_field(name, value)
