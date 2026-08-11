from models.Book import Book
import json

class BookManager:
    def __init__ (self,file_path: str):
        self.file_path = file_path
        self.books: dict[str, Book]={}

    def load_books(self)->None:
        with open(self.file_path,"r") as file:
            data = json.load(file)
        for book_id, book_data in data["books"].items():
            self.books[book_id]=Book.from_dict(book_data)

    def save_books(self) -> None:
        data = {
            "books": {}
        }

        for book_id, book in self.books.items():
            data["books"][book_id] = book.to_dict()

        with open(self.file_path, "w") as file:
            json.dump(data, file, indent=4)

    def add_book(self, book:Book) ->tuple[bool, str]:
        if book.id not in self.books:
            self.books[book.id]=book
            self.save_books()
            return True,"Book added successfully"
        return False,"Book already added"

    def update_book(self, id:str, updates:dict) -> tuple:
        if id in self.books:
            book = self.books[id]
            for key, value in updates.items():
                if key == "title":
                    book.title = value
                elif key == "authors":
                    book.authors = value
                elif key == "publication_year":
                    book.publication_year = value
                elif key == "subjects":
                    book.subjects = value
                elif key == "status":
                    book.status = value
                elif key == "rating":
                    book.rating = value
                elif key == "notes":
                    book.notes = value
            self.save_books()
            return True,"Book updated successfully"
        return False,"Book not found"

    def delete_book(self, id:str) -> tuple:
        if id in self.books:
            del self.books[id]
            self.save_books()
            return True,"Book deleted successfully"
        return False,"Book not found"

    def filter_books(self, status:str | None = None, min_rating:float|None=None) -> list[Book]:
        filtered_books = []
        for book in self.books.values():
            status_match = status is None or book.status == status
            rating_match = (
                min_rating is None
                or (
                    book.rating is not None
                    and book.rating > min_rating
                )
            )
            if status_match and rating_match:
               filtered_books.append(book)
        return filtered_books


    def sort_books( self,key: str, reverse: bool = False) -> list[Book]:
        books = list(self.books.values())

        if key == "title":
            return sorted(
                books,
                key=lambda book: book.title,
                reverse=reverse
            )

        elif key == "publication_year":
            return sorted(
                books,
                key=lambda book: book.publication_year,
                reverse=reverse
            )

        elif key == "rating":
            return sorted(
                books,
                key=lambda book: (
                    book.rating
                    if book.rating is not None
                    else 0
                ),
                reverse=reverse
            )

        else:
            return books

    def search_books(self, keyword: str) -> list[Book]:
        results = []
        keyword=keyword.lower()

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
            average_rating = 0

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
        )

        statistics["total_books"] = total_books
        statistics["status_count"] = status_count
        statistics["average_rating"] = average_rating
        statistics["top_ratings"] = top_ratings
        statistics["subject_counts"] = subject_count
        statistics["most_common_subjects"] = sorted_subjects

        return statistics