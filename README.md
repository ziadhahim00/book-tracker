# 📚 Book Tracker

A command-line Python application for building and managing a personal reading library.

Book Tracker is more than a simple CRUD exercise. It combines **object-oriented programming, JSON persistence, API integration, filtering, sorting, statistics, input handling, and testing** in one complete project.

The project was built as a practical way to turn Python concepts into a real working application with a clean structure and clear separation of responsibilities.

---

## ✨ What the Project Can Do

With Book Tracker, the user can:

- Search for books using the **Open Library API**
- Search inside saved books
- Add books manually
- View all saved books
- Filter books by reading status
- Filter books by minimum rating
- Sort books by title, publication year, or rating
- Update book status, rating, and notes
- Delete books
- View useful reading statistics
- Save and reload data using JSON

---

## 🧠 What I Practiced in This Project

This project helped me apply several important Python concepts in one place:

- Object-Oriented Programming
- Classes and objects
- Dictionaries and lists
- JSON file handling
- API requests
- Error handling
- Loops and conditionals
- Match-case menus
- Data filtering and sorting
- Basic statistics
- Modular project structure
- Testing with pytest

The project was designed so that each part has a clear responsibility instead of putting everything inside one file.

---

## 🏗️ Project Architecture

```text
book_tracker/
├── data/                    # created on the first save, not in Git
│   ├── books.json
│   └── books.json.bak
│
├── models/
│   └── Book.py
│
├── services/
│   ├── Book_manager.py
│   └── open_library_api.py
│
├── tests/
│   ├── conftest.py
│   ├── test_book.py
│   ├── test_book_manager.py
│   ├── test_cli.py
│   ├── test_open_library_api.py
│   └── test_storage.py
│
├── main.py
├── pytest.ini
├── requirements.txt
└── README.md
```

### Main Components

**Book**

Represents a single book and stores its information such as title, authors, publication year, subjects, status, rating, and notes. It also holds the rules for a valid value of each field.

**BookManager**

Handles the main book-management logic including adding, deleting, updating, searching, filtering, sorting, saving, loading, and generating statistics.

**OpenLibraryAPI**

Connects to Open Library and searches for books by title. The returned API data is simplified before being used by the application. A failed search raises `OpenLibraryError` with a readable message, so it is never confused with "no books found".

**main.py**

Connects all project components together and provides the interactive command-line interface.

---

## 🚀 Main Menu

When the application starts, the user can choose from the following options:

```text
1. Search Open Library
2. Search saved books
3. Add a book manually
4. View all books
5. Filter books
6. Sort books
7. Update a book
8. Delete a book
9. Show statistics
10. Exit
```

---

## 🔎 Example Workflow

A typical workflow could look like this:

1. Start the application.
2. Search Open Library for a book.
3. View the returned search results.
4. Choose one of the results.
5. The application turns it into a Book object and saves it.
6. Update its reading status or rating later.
7. Filter or sort the collection.
8. View statistics about the saved books.

This flow connects the external API, Python objects, application logic, and JSON storage together.

---

## ✅ Valid Values

| Field | Accepted |
|---|---|
| ID, title | Any text, not blank |
| Authors, subjects | Text separated by commas, or blank |
| Publication year | A whole number from 1 to five years from now, or blank |
| Status | `Want to Read`, `Reading`, or `Completed`, in any letter case |
| Rating | A number from 0 to 5, or blank for unrated |

An invalid value shows a message and changes nothing. The minimum rating in the filter is inclusive. Books without a year or rating come last when sorting by it.

---

## 💾 Data Persistence

The application stores books locally in:

```text
data/books.json
```

This means the collection is preserved even after the program is closed.

When the program starts, the saved books are loaded again into the application.

The library is protected against data loss:

- Each save writes a temporary file first and then replaces the old one. If saving fails, the old file stays and the change is cancelled.
- The version before the last change is kept in `books.json.bak`.
- A damaged file is renamed to `books.json.damaged-<date>`, never deleted. The library is then restored from the backup if there is one.
- One unreadable book does not block the others. It is skipped with a warning, and its data stays in the file.

To start over with an empty library, remove both `books.json` and `books.json.bak`.

---

## 📊 Statistics

The application can generate useful information about the saved collection, including:

- Total number of books
- Number of books in each reading status
- Average rating of the rated books
- Subject frequency
- Five most common subjects
- Five top-rated books

---

## 🌐 Open Library Integration

The project uses the Open Library search API to retrieve real book information.

The application extracts only the fields it needs, such as:

- Book ID
- Title
- Authors
- Publication year
- Subjects (up to 10 for each book)

This keeps the rest of the application independent from the large raw API response.

---

## 🧪 Testing

The project includes tests to verify that the main components work correctly.

To run the tests:

```bash
pytest
```

The tests need no internet connection. Open Library is replaced with a mock, and any test that tries to go online fails.

They cover:

- Creating, checking, adding, updating, deleting, searching, filtering, and sorting books
- Statistics, including an empty library
- Missing, damaged, and unreadable files, and saves that fail
- API timeouts, connection errors, HTTP errors, and unexpected answers
- All ten menu options, and the real program started from another folder

### Not tested yet

- **Live Open Library search.** The API was tested with mocks and a local stand-in server, not against the real service.
- **Windows.** All tests ran on Linux, with Python 3.10 to 3.13.

---

## ⚙️ Requirements

- Python 3.10+
- requests
- pytest

Install the required packages using:

```bash
pip install -r requirements.txt
```

---

## ▶️ How to Run

Clone the repository or download the project, open a terminal inside the project folder, and install the requirements.

Run:

```bash
python main.py
```

The interactive menu will appear in the terminal.

---

## 🎯 Project Goals

The main goal of this project was to move beyond isolated Python exercises and build a complete application where multiple concepts work together.

Instead of only practicing individual functions, this project focuses on:

- Designing classes with clear responsibilities
- Organizing code across multiple modules
- Working with real API data
- Persisting application data
- Handling user input safely
- Testing important functionality
- Building a usable CLI application from start to finish

---

## 🔮 Future Improvements

Possible future improvements include:

- Add a graphical user interface
- Replace JSON storage with a database
- Add advanced search filters
- Add reading progress tracking
- Add favorite books
- Add user accounts
- Add export options
- Package the project as an installable Python application

---

## 🛠️ Technologies Used

- Python
- JSON
- Open Library API
- Requests
- Pytest

---

## 👨‍💻 Author

**Ziyad Hashem**

Built as a hands-on Python project to practice software structure, APIs, data persistence, and application logic.
