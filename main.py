from models.Book import Book
from services.Book_manager import BookManager
from services.open_library_api import OpenLibraryAPI

manager = BookManager("data/books.json")
api = OpenLibraryAPI()

manager.load_books()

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

    user_request= input("Choose an option:")

    match user_request:
        case "1":
            title = input("Enter the title of the book: ")

            results = api.search_by_title(title)

            if not results:
                print("No books found.")
                continue

            for index, book_data in enumerate(results, start=1):#كل عنصر مع رقم يبدا من 1
                print(
                    f"{index}. {book_data['title']} | "
                    f"Authors: {book_data['authors']} | "
                    f"Year: {book_data['publication_year']}"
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
             query = input("Enter the title of the book: ")
             result= manager.search_books(query)
             if not result:
                 print("No books found.")
                 continue
             for i in result:
                 print(f"{i.id}| {i.title}|{i.authors}| {i.status }.|{i.rating}")

        case "3":
            id = str(input("Enter the book id: "))
            title = str(input("Enter the book title: "))
            authors_input = str(input("Enter the book authors: "))
            authors = authors_input.split(", ")
            publication_year = int(input("Enter the book publication year: "))
            subject_input = str(input("Enter the book subjects: "))
            subjects = subject_input.split(", ")
            status = str(input("Enter the book status: "))
            rating_input = input("Enter the book rating: ")
            if rating_input=="":
                rating = None
            else:
                rating = float(rating_input)
            notes = str(input("Enter the book notes: "))

            book = Book(id, title, authors, publication_year, subjects, status, rating, notes)
            success, message = manager.add_book(book)
            print(message)
        case "4":
            if not manager.books:
                print("No books found.")
                continue
            for book in manager.books.values():
                print(
                    f"ID: {book.id} | "
                    f"Title: {book.title} | "
                    f"Authors: {book.authors} | "
                    f"Year: {book.publication_year} | "
                    f"Status: {book.status} | "
                    f"Rating: {book.rating}"
                )

        case "5":
            status = input("Enter the book status: ") or None
            rating_input = input("Enter the minimum rating: ")

            if rating_input:
                min_rating = float(rating_input)
            else:
                min_rating = None

            results= manager.filter_books(status, min_rating)
            if not results:
                print("No books found.")
                continue
            else:
                for book in results:
                    print(
                        f"ID: {book.id} | "
                        f"Title: {book.title} | "
                        f"Authors: {book.authors} | "
                        f"Year: {book.publication_year} | "
                        f"Status: {book.status} | "
                        f"Rating: {book.rating}"
                    )

        case "6":
            print("1. Sort by title")
            print("2. Sort by publication year")
            print("3. Sort by rating")

            sort_choice = input("Choose an option: ")

            if sort_choice == "1":
                result = manager.sort_books("title")
            elif sort_choice == "2":
                result = manager.sort_books("publication_year")
            elif sort_choice == "3":
                result = manager.sort_books("rating")
            else:
                print("Invalid choice.")
                continue

            for book in result:
                print(
                    f"ID: {book.id} | "
                      f"Title: {book.title} | "
                      f"Authors: {book.authors} | "
                      f"Year: {book.publication_year} | "
                      f"Status: {book.status} | "
                      f"Rating: {book.rating}"
                      )
        case "7":
            book_id = input("Enter book ID: ")

            if book_id not in manager.books:
                print("Book not found.")
                continue

            print("1. Update status")
            print("2. Update rating")
            print("3. Update notes")

            update_choice = input("Choose an option: ")

            if update_choice == "1":
                new_status = input("Enter new status: ")

                success, message = manager.update_book(
                    book_id,
                    status =new_status
                )

                print(message)

            elif update_choice == "2":
                try:
                    new_rating = float(input("Enter new rating: "))

                    success, message = manager.update_book(
                        book_id,
                        rating=new_rating
                    )

                    print(message)

                except ValueError:
                    print("Rating must be a number.")

            elif update_choice == "3":
                new_notes = input("Enter new notes: ")

                success, message = manager.update_book(
                    book_id,
                    notes=new_notes
                )

                print(message)

            else:
                print("Invalid choice.")

        case "8":
            book_id = input("Enter book ID to delete: ")

            success, message = manager.delete_book(book_id)

            print(message)

        case "9":
            statistics = manager.show_statistics()

            print(f"Total books: {statistics['total_books']}")
            print(f"Status count: {statistics['status_count']}")
            print(f"Average rating: {statistics['average_rating']}")
            print(f"Subject counts: {statistics['subject_counts']}")
            print(f"Most common subjects: {statistics['most_common_subjects']}")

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
