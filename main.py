import sys
from pathlib import Path

from models.Book import Book
from services.Book_manager import BookManager, StorageError
from services.open_library_api import OpenLibraryAPI, OpenLibraryError

# Next to this file, so the same library opens from any folder.
DATA_FILE = Path(__file__).resolve().parent / "data" / "books.json"
STATUS_OPTIONS = " / ".join(Book.STATUSES)


def ask_field(name: str, prompt: str, default=None):
    """Ask until the answer is valid for this book field."""
    while True:
        answer = input(prompt).strip()
        if not answer and default is not None:
            return default
        try:
            return Book.clean_field(name, answer)
        except ValueError as error:
            print(error)


def ask_book_id(manager: BookManager, prompt: str) -> str:
    book_id = input(prompt)
    # Older versions could save an ID with spaces around it, so try it as typed first.
    return book_id if book_id in manager.books else book_id.strip()


def show_value(value) -> str:
    return "-" if value is None else str(value)


def show_books(books) -> None:
    if not books:
        print("No books found.")
        return
    for book in books:
        print(
            f"ID: {book.id} | "
            f"Title: {book.title} | "
            f"Authors: {', '.join(book.authors) or 'Unknown'} | "
            f"Year: {show_value(book.publication_year)} | "
            f"Status: {book.status} | "
            f"Rating: {show_value(book.rating)}"
        )


def show_counts(counts) -> str:
    return ", ".join(f"{name} ({count})" for name, count in counts) or "none"


def run_menu(manager: BookManager, api: OpenLibraryAPI) -> None:
    while True:
        print("1. Search Open Library")
        print("2. Search saved books")
        print("3. Add a book manually")
        print("4. View all books")
        print("5. Filter books")
        print("6. Sort books")
        print("7. Update a book")
        print("8. Delete a book")
        print("9. Show statistics")
        print("10. Exit")

        user_request = input("Choose an option: ").strip()

        match user_request:
            case "1":
                title = ask_field("title", "Enter the title of the book: ")

                try:
                    results = api.search_by_title(title)
                except OpenLibraryError as error:
                    print(error)
                    continue

                if not results:
                    print("No books found.")
                    continue

                for index, book_data in enumerate(results, start=1):
                    print(
                        f"{index}. {book_data['title']} | "
                        f"Authors: {', '.join(book_data['authors']) or 'Unknown'} | "
                        f"Year: {show_value(book_data['publication_year'])}"
                    )

                try:
                    choice = int(input("Choose a book number to add, or 0 to cancel: "))

                    if choice == 0:
                        continue

                    if choice < 1 or choice > len(results):
                        print("Invalid choice.")
                        continue

                    selected_book = results[choice - 1]

                    book = Book(
                        id=selected_book["id"],
                        title=selected_book["title"],
                        authors=selected_book["authors"],
                        publication_year=selected_book["publication_year"],
                        subjects=selected_book["subjects"],
                        status="Want to Read",
                        rating=None,
                        notes=""
                    )

                    success, message = manager.add_book(book)
                    print(message)

                except ValueError:
                    print("Please enter a number.")

            case "2":
                query = ask_field("title", "Enter the title of the book: ")
                show_books(manager.search_books(query))

            case "3":
                id = ask_field("id", "Enter the book id: ")
                if id in manager.books:
                    print("Book already added")
                    continue
                title = ask_field("title", "Enter the book title: ")
                authors = ask_field("authors", "Enter the book authors, separated by commas: ")
                publication_year = ask_field(
                    "publication_year", "Enter the book publication year (Enter to skip): "
                )
                subjects = ask_field("subjects", "Enter the book subjects, separated by commas: ")
                status = ask_field(
                    "status", f"Enter the book status ({STATUS_OPTIONS}): ", default=Book.STATUSES[0]
                )
                rating = ask_field("rating", "Enter the book rating from 0 to 5 (Enter to skip): ")
                notes = ask_field("notes", "Enter the book notes: ")

                book = Book(id, title, authors, publication_year, subjects, status, rating, notes)
                success, message = manager.add_book(book)
                print(message)

            case "4":
                show_books(manager.books.values())

            case "5":
                status = input(f"Enter the book status ({STATUS_OPTIONS}, or Enter for any): ").strip() or None
                min_rating = ask_field("rating", "Enter the minimum rating from 0 to 5 (Enter for any): ")

                show_books(manager.filter_books(status, min_rating))

            case "6":
                print("1. Sort by title")
                print("2. Sort by publication year")
                print("3. Sort by rating (highest first)")

                sort_choice = input("Choose an option: ").strip()

                if sort_choice == "1":
                    result = manager.sort_books("title")
                elif sort_choice == "2":
                    result = manager.sort_books("publication_year")
                elif sort_choice == "3":
                    result = manager.sort_books("rating", reverse=True)
                else:
                    print("Invalid choice.")
                    continue

                show_books(result)

            case "7":
                book_id = ask_book_id(manager, "Enter book ID: ")

                if book_id not in manager.books:
                    print("Book not found.")
                    continue

                print("1. Update status")
                print("2. Update rating")
                print("3. Update notes")

                update_choice = input("Choose an option: ").strip()

                if update_choice == "1":
                    new_status = input(f"Enter new status ({STATUS_OPTIONS}): ")
                    success, message = manager.update_book(book_id, {"status": new_status})
                    print(message)

                elif update_choice == "2":
                    new_rating = input("Enter new rating from 0 to 5 (Enter to clear it): ").strip()
                    success, message = manager.update_book(book_id, {"rating": new_rating})
                    print(message)

                elif update_choice == "3":
                    new_notes = input("Enter new notes: ")
                    success, message = manager.update_book(book_id, {"notes": new_notes})
                    print(message)

                else:
                    print("Invalid choice.")

            case "8":
                book_id = ask_book_id(manager, "Enter book ID to delete: ")

                success, message = manager.delete_book(book_id)

                print(message)

            case "9":
                statistics = manager.show_statistics()

                print(f"Total books: {statistics['total_books']}")
                print(f"Status count: {show_counts(statistics['status_count'].items())}")

                if statistics["average_rating"] is None:
                    print("Average rating: no rated books yet")
                else:
                    print(f"Average rating: {statistics['average_rating']:.2f}")

                print(f"Subject counts: {show_counts(statistics['subject_counts'].items())}")
                print(f"Most common subjects: {show_counts(statistics['most_common_subjects'])}")

                print("Top-rated books:")

                for book in statistics["top_rated_books"]:
                    print(
                        f"{book.title} | "
                        f"Rating: {book.rating}"
                    )

            case "10":
                print("Goodbye!")
                break

            case _:
                print("Invalid choice.")


def main() -> int:
    manager = BookManager(str(DATA_FILE))

    try:
        manager.load_books()
    except StorageError as error:
        print(f"{error}\nThe application stopped so that your library is not overwritten.")
        return 1

    for warning in manager.warnings:
        print(f"Warning: {warning}")

    try:
        run_menu(manager, OpenLibraryAPI())
    except (EOFError, KeyboardInterrupt):
        print("\nGoodbye!")
    return 0


if __name__ == "__main__":
    # A character the terminal cannot show must not stop the application.
    sys.stdin.reconfigure(errors="replace")
    sys.stdout.reconfigure(errors="replace")
    sys.exit(main())
