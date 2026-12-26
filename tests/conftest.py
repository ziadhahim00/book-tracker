import pytest
import requests

from models.Book import Book
from services.Book_manager import BookManager


@pytest.fixture(autouse=True)
def no_internet(monkeypatch):
    """Any test that forgets to mock the API fails instead of going online."""
    def blocked(*args, **kwargs):
        raise AssertionError("A test tried to use the internet")

    monkeypatch.setattr(requests.sessions.Session, "request", blocked)


@pytest.fixture
def make_book():
    def make(id="1", **changes):
        fields = {
            "title": "Python",
            "authors": ["Author"],
            "publication_year": 2024,
            "subjects": ["Programming"],
            "status": "Want to Read",
            "rating": None,
            "notes": "",
        }
        return Book(id, **{**fields, **changes})
    return make


@pytest.fixture
def manager(tmp_path, make_book):
    """A saved library of three books: rated 4, rated 5, and unrated with no year."""
    manager = BookManager(str(tmp_path / "books.json"))
    manager.add_book(make_book("a", title="banana", publication_year=2020, status="Completed",
                               rating=4, subjects=["Food", "Python"]))
    manager.add_book(make_book("b", title="Apple", publication_year=1999, status="Completed",
                               rating=5, subjects=["Python"]))
    manager.add_book(make_book("c", title="Cherry", publication_year=None, subjects=[]))
    return manager
