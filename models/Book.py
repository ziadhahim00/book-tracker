class Book:
    def __init__(self, id:str, title:str, authors:list, publication_year:int, subjects:list,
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
    def from_dict(cls,data: dict)-> "Book":
        return cls(
            data["id"],
            data["title"],
            data["authors"],
            data["publication_year"],
            data["subjects"],
            data["status"],
            data["rating"],
            data["notes"]
        )


