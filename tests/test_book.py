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