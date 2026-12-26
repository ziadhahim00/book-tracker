from models.Book import Book
from datetime import datetime
from pathlib import Path
import json
import os
import shutil
import tempfile


class StorageError(Exception):
    """The library file could not be read or written."""


class BookManager:
    def __init__ (self,file_path: str):
        self.file_path = file_path
        self.backup_path = f"{file_path}.bak"
        self.books: dict[str, Book]={}
        # Saved records that cannot be shown. They are written back untouched.
        self.unreadable: dict[str, object] = {}
        # Messages about the last load, for the interface to show.
        self.warnings: list[str] = []

    def load_books(self)->None:
        self.books = {}
        self.unreadable = {}
        self.warnings = []

        records = self._read_or_set_aside(self.file_path)

        if records is None:
            records = self._read_or_set_aside(self.backup_path)
            if records is None:
                return
            self.warnings.append("Your library was restored from the last backup.")
            self._sort_records(records)
            self.save_books()
            return

        self._sort_records(records)

    def _sort_records(self, records: dict) -> None:
        """Split saved records into usable books and unreadable ones."""
        for book_id, book_data in records.items():
            try:
                book = Book.from_dict(book_data)
                if book.id != book_id:
                    raise ValueError("its id does not match the key it is saved under")
                self.books[book_id] = book
            except ValueError as error:
                self.unreadable[book_id] = book_data
                self.warnings.append(
                    f"Book '{book_id}' was skipped because {error}. "
                    "Its data is still in the library file."
                )

    def _read_or_set_aside(self, path: str) -> dict | None:
        """Return the saved records, or None if the file is missing or damaged.

        A damaged file is renamed, never deleted, so its content can be recovered.
        """
        try:
            with open(path, "r", encoding="utf-8-sig") as file:
                data = json.load(file)
            if not isinstance(data, dict) or not isinstance(data.get("books"), dict):
                raise ValueError("the file has no 'books' section")
            return data["books"]
        except FileNotFoundError:
            return None
        except OSError as error:
            raise StorageError(f"Could not read {path}: {error}") from error
        except (ValueError, RecursionError):
            # Bad JSON, bad text encoding, or the wrong structure.
            stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
            damaged_path = f"{path}.damaged-{stamp}"
            try:
                os.replace(path, damaged_path)
            except OSError as error:
                raise StorageError(f"{path} is damaged and could not be set aside: {error}") from error
            self.warnings.append(f"{path} was damaged. It was kept as {damaged_path}.")
            return None

    def save_books(self) -> None:
        """Save through a temporary file, so a failed save leaves the old file intact."""
        data = {
            "books": dict(self.unreadable)
        }

        for book_id, book in self.books.items():
            data["books"][book_id] = book.to_dict()

        temp_path = None
        try:
            text = json.dumps(data, indent=4)
            folder = Path(self.file_path).parent
            folder.mkdir(parents=True, exist_ok=True)

            with tempfile.NamedTemporaryFile(
                "w", encoding="utf-8", dir=folder, prefix="books-", suffix=".tmp", delete=False
            ) as file:
                temp_path = file.name
                file.write(text)
                file.flush()
                os.fsync(file.fileno())

            if os.path.exists(self.file_path):
                shutil.copyfile(self.file_path, self.backup_path)
            os.replace(temp_path, self.file_path)
        except (OSError, TypeError, ValueError) as error:
            if temp_path is not None and os.path.exists(temp_path):
                os.remove(temp_path)
            raise StorageError(f"Could not save the library: {error}") from error

    def _commit(self, books: dict[str, Book], message: str) -> tuple[bool, str]:
        """Save a changed collection. If saving fails, go back to the old one."""
        previous = self.books
        self.books = books
        try:
            self.save_books()
        except StorageError as error:
            self.books = previous
            return False, f"{error}. Nothing was changed."
        return True, message

    def add_book(self, book:Book) ->tuple[bool, str]:
        try:
            cleaned = {
                name: Book.clean_field(name, value)
                for name, value in book.to_dict().items()
            }
        except ValueError as error:
            return False, str(error)

        new_book = Book(**cleaned)
        if new_book.id in self.books:
            return False,"Book already added"
        if new_book.id in self.unreadable:
            return False,"This ID belongs to a saved book that could not be read"
        return self._commit({**self.books, new_book.id: new_book}, "Book added successfully")

    def update_book(self, id:str, updates:dict) -> tuple[bool, str]:
        if id not in self.books:
            return False,"Book not found"
        if "id" in updates:
            return False,"The book ID cannot be changed"
        if not updates:
            return False,"Nothing to update"

        # Check every value first, so a bad one never leaves a half-updated book.
        try:
            cleaned = {
                name: Book.clean_field(name, value)
                for name, value in updates.items()
            }
        except ValueError as error:
            return False, str(error)

        updated_book = Book(**{**self.books[id].to_dict(), **cleaned})
        return self._commit({**self.books, id: updated_book}, "Book updated successfully")

    def delete_book(self, id:str) -> tuple[bool, str]:
        if id not in self.books:
            return False,"Book not found"
        remaining = {
            book_id: book
            for book_id, book in self.books.items()
            if book_id != id
        }
        return self._commit(remaining, "Book deleted successfully")

    def filter_books(self, status:str | None = None, min_rating:float|None=None) -> list[Book]:
        filtered_books = []
        wanted_status = status.strip().lower() if status is not None else None
        for book in self.books.values():
            status_match = wanted_status is None or book.status.lower() == wanted_status
            rating_match = (
                min_rating is None
                or (
                    book.rating is not None
                    and book.rating >= min_rating
                )
            )
            if status_match and rating_match:
               filtered_books.append(book)
        return filtered_books


    def sort_books( self,key: str, reverse: bool = False) -> list[Book]:
        """Sort by title, publication_year or rating. Books without a value come last."""
        books = list(self.books.values())

        if key == "title":
            return sorted(
                books,
                key=lambda book: book.title.lower(),
                reverse=reverse
            )

        elif key in ("publication_year", "rating"):
            known = [book for book in books if getattr(book, key) is not None]
            unknown = [book for book in books if getattr(book, key) is None]
            return sorted(
                known,
                key=lambda book: getattr(book, key),
                reverse=reverse
            ) + unknown

        else:
            return books

    def search_books(self, keyword: str) -> list[Book]:
        results = []
        keyword=keyword.strip().lower()

        for book in self.books.values():
            book_match = keyword in book.title.lower()
            if book_match:
                results.append(book)
        return results

    def show_statistics(self) -> dict:
        statistics = {}

        total_books = len(self.books)

        status_count = {}
        ratings = []
        subject_count = {}

        for book in self.books.values():

            if book.status in status_count:
                status_count[book.status] += 1
            else:
                status_count[book.status] = 1

            if book.rating is not None:
                ratings.append(book.rating)

            for subject in book.subjects:
                if subject in subject_count:
                    subject_count[subject] += 1
                else:
                    subject_count[subject] = 1

        if ratings:
            average_rating = sum(ratings) / len(ratings)
        else:
            average_rating = None

        top_ratings = sorted(
            [
                book
                for book in self.books.values()
                if book.rating is not None
            ],
            key=lambda book: book.rating,
            reverse=True
        )[:5]

        sorted_subjects = sorted(
            subject_count.items(),
            key=lambda item: item[1],
            reverse=True
        )[:5]

        statistics["total_books"] = total_books
        statistics["status_count"] = status_count
        statistics["average_rating"] = average_rating
        statistics["top_rated_books"] = top_ratings
        statistics["subject_counts"] = subject_count
        statistics["most_common_subjects"] = sorted_subjects

        return statistics
