import requests

class OpenLibraryAPI:
    def __init__(self):
        self.base_url = "https://openlibrary.org/search.json"

    def search_by_title(self, query:str)-> list[dict]:
        try:
            response = requests.get(
                self.base_url,
                params={"q": query},
                timeout=5
            )

            response.raise_for_status()
            data = response.json()

            results = []

            for book_data in data["docs"][:10]:
                book = {
                    "id": book_data.get("key", "").replace("/works/", ""),
                    "title": book_data.get("title", "Unknown title"),
                    "authors": book_data.get("author_name", []),
                    "publication_year": book_data.get("first_publish_year"),
                    "subjects": book_data.get("subject", [])
                }

                results.append(book)

            return results

        except requests.exceptions.RequestException as error:
            print(f"Network error: {error}")
            return []

