import requests

from models.Book import Book


class OpenLibraryError(Exception):
    """The search failed. The message is written for the user."""


class OpenLibraryAPI:
    MAX_RESULTS = 10
    # Popular books have hundreds of subjects, which would drown the statistics.
    MAX_SUBJECTS = 10

    def __init__(self):
        self.base_url = "https://openlibrary.org/search.json"

    def search_by_title(self, query:str)-> list[dict]:
        """Return up to 10 matches. An empty list means no match, not a failure."""
        query = query.strip()
        if not query:
            return []

        try:
            response = requests.get(
                self.base_url,
                params={
                    "title": query,
                    # Subjects are only returned when asked for by name.
                    "fields": "key,title,author_name,first_publish_year,subject",
                    "limit": self.MAX_RESULTS
                },
                headers={"User-Agent": "BookTracker/1.0"},
                timeout=10
            )
            response.raise_for_status()
            data = response.json()

        except requests.exceptions.Timeout as error:
            raise OpenLibraryError("Open Library took too long to answer. Please try again.") from error
        except requests.exceptions.HTTPError as error:
            code = error.response.status_code
            if code == 429:
                message = "Too many searches in a short time. Please wait a minute and try again."
            elif code >= 500:
                message = f"Open Library is having problems right now (error {code}). Please try again later."
            else:
                message = f"Open Library refused the search (error {code})."
            raise OpenLibraryError(message) from error
        except ValueError as error:
            raise OpenLibraryError("Open Library sent an answer that could not be read.") from error
        except requests.exceptions.RequestException as error:
            raise OpenLibraryError("Could not reach Open Library. Check your internet connection.") from error

        docs = data.get("docs") if isinstance(data, dict) else None
        if not isinstance(docs, list):
            raise OpenLibraryError("Open Library sent an answer that could not be read.")

        books = [self._simplify(book_data) for book_data in docs]
        return [book for book in books if book is not None][:self.MAX_RESULTS]

    def _simplify(self, book_data) -> dict | None:
        """Keep only the fields the application needs. Without an ID a result cannot be saved."""
        if not isinstance(book_data, dict) or not isinstance(book_data.get("key"), str):
            return None

        book_id = book_data["key"].replace("/works/", "").strip()
        if not book_id:
            return None

        return {
            "id": book_id,
            "title": self._valid_or("title", book_data.get("title"), "Unknown title"),
            "authors": self._valid_or("authors", book_data.get("author_name"), []),
            "publication_year": self._valid_or(
                "publication_year", book_data.get("first_publish_year"), None
            ),
            "subjects": self._valid_or("subjects", book_data.get("subject"), [])[:self.MAX_SUBJECTS]
        }

    @staticmethod
    def _valid_or(name: str, value, default):
        try:
            return Book.clean_field(name, value)
        except ValueError:
            return default
