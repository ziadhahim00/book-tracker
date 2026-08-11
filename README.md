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
├── data/
│   └── books.json
│
├── models/
│   └── Book.py
│
├── services/
│   ├── Book_manager.py
│   └── open_library_api.py
│
├── tests/
│
├── utils/
│   └── helpers.py
│
├── main.py
├── requirements.txt
└── README.md
```

### Main Components

**Book**

Represents a single book and stores its information such as title, authors, publication year, subjects, status, rating, and notes.

**BookManager**

Handles the main book-management logic including adding, deleting, updating, searching, filtering, sorting, saving, loading, and generating statistics.

**OpenLibraryAPI**

Connects to Open Library and searches for books by title. The returned API data is simplified before being used by the application.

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
5. Convert the selected result into a Book object.
6. Add it to the local collection.
7. Update its reading status or rating later.
8. Filter or sort the collection.
9. View statistics about the saved books.

This flow connects the external API, Python objects, application logic, and JSON storage together.

---

## 💾 Data Persistence

The application stores books locally in:

```text
data/books.json
```

This means the collection is preserved even after the program is closed.

When the program starts, the saved books are loaded again into the application.

---

## 📊 Statistics

The application can generate useful information about the saved collection, including:

- Total number of books
- Number of books in each reading status
- Average rating
- Subject frequency
- Most common subjects
- Top-rated books

---

## 🌐 Open Library Integration

The project uses the Open Library search API to retrieve real book information.

The application extracts only the fields it needs, such as:

- Book ID
- Title
- Authors
- Publication year
- Subjects

This keeps the rest of the application independent from the large raw API response.

---

## 🧪 Testing

The project includes tests to verify that the main components work correctly.

To run the tests:

```bash
pytest
```

The tests cover important application behavior such as book creation, book management operations, and API search behavior.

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

Clone the repository or download the project, then open a terminal inside the project folder.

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
- Improve automated testing
- Package the project as an installable Python application

---

## 🛠️ Technologies Used

- Python
- Object-Oriented Programming
- JSON
- Open Library API
- Requests
- Pytest

---

## 👨‍💻 Author

**Ziyad Hashem**

Built as a hands-on Python project to practice software structure, APIs, data persistence, and application logic.
