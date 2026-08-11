from models.Book import Book
from services.Book_manager import BookManager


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

    assert success == True
    assert "1" in manager.books