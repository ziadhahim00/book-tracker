import math
from datetime import date


class Book:
    STATUSES = ("Want to Read", "Reading", "Completed")
    MIN_RATING = 0
    MAX_RATING = 5

    def __init__(self, id:str, title:str, authors:list, publication_year:int | None, subjects:list,
                 status:str, rating:float | None, notes:str
                 ):
        self.id = id
        self.title = title
        self.authors = authors
        self.publication_year = publication_year
        self.subjects = subjects
        self.status = status
        self.rating = rating
        self.notes = notes

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "authors": self.authors,
            "publication_year": self.publication_year,
            "subjects": self.subjects,
            "status": self.status,
            "rating": self.rating,
            "notes": self.notes
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Book":
        """Build a book from saved data, or raise ValueError if the data is unusable.

        Only types are checked here. A saved rating of 9 or a custom status is
        kept as it is, so that opening an older library never changes it.
        """
        if not isinstance(data, dict):
            raise ValueError("the record is not a JSON object")

        for name in ("id", "title"):
            if not isinstance(data.get(name), str) or not data[name].strip():
                raise ValueError(f"'{name}' is missing or is not text")

        authors = data.get("authors", [])
        subjects = data.get("subjects", [])
        for name, value in (("authors", authors), ("subjects", subjects)):
            if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
                raise ValueError(f"'{name}' is not a list of text values")

        status = data.get("status", cls.STATUSES[0])
        notes = data.get("notes", "")
        for name, value in (("status", status), ("notes", notes)):
            if not isinstance(value, str):
                raise ValueError(f"'{name}' is not text")

        year = data.get("publication_year")
        if year is not None and type(year) is not int:
            raise ValueError("'publication_year' is not a whole number")

        rating = data.get("rating")
        if rating is not None and (type(rating) not in (int, float) or not math.isfinite(rating)):
            raise ValueError("'rating' is not a number")

        return cls(data["id"], data["title"], authors, year, subjects, status, rating, notes)

    @classmethod
    def clean_field(cls, name: str, value):
        """Return a tidy, valid value for one field, or raise ValueError with a clear message."""
        if name in ("id", "title"):
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"The {name} cannot be empty.")
            return value.strip()

        if name in ("authors", "subjects"):
            return cls._clean_list(name, value)

        if name == "publication_year":
            return cls._clean_year(value)

        if name == "status":
            return cls._clean_status(value)

        if name == "rating":
            return cls._clean_rating(value)

        if name == "notes":
            if not isinstance(value, str):
                raise ValueError("The notes must be text.")
            return value.strip()

        raise ValueError(f"Unknown book field: {name}")

    @staticmethod
    def _clean_list(name: str, value) -> list[str]:
        """Accept a list, or text separated by commas. Blanks and repeats are dropped."""
        items = value.split(",") if isinstance(value, str) else value
        if not isinstance(items, (list, tuple)) or not all(isinstance(item, str) for item in items):
            raise ValueError(f"The {name} must be a list of text values.")
        return list(dict.fromkeys(item.strip() for item in items if item.strip()))

    @staticmethod
    def _clean_year(value) -> int | None:
        if value is None or value == "":
            return None
        latest = date.today().year + 5
        message = f"The publication year must be a whole number from 1 to {latest}."
        if isinstance(value, (bool, float)):
            raise ValueError(message)
        try:
            year = int(value)
        except (TypeError, ValueError):
            raise ValueError(message) from None
        if not 1 <= year <= latest:
            raise ValueError(message)
        return year

    @classmethod
    def _clean_status(cls, value) -> str:
        if isinstance(value, str):
            for status in cls.STATUSES:
                if value.strip().lower() == status.lower():
                    return status
        raise ValueError(f"The status must be one of: {', '.join(cls.STATUSES)}.")

    @classmethod
    def _clean_rating(cls, value) -> float | None:
        if value is None or value == "":
            return None
        message = f"The rating must be a number from {cls.MIN_RATING} to {cls.MAX_RATING}."
        if isinstance(value, bool):
            raise ValueError(message)
        try:
            rating = float(value)
        except (TypeError, ValueError, OverflowError):
            raise ValueError(message) from None
        # NaN fails this comparison too.
        if not cls.MIN_RATING <= rating <= cls.MAX_RATING:
            raise ValueError(message)
        return rating
