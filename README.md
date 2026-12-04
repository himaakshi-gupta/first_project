# Library Management System

A console based Library Management System written in Python with a MySQL database. It was built as a
Software Engineering group assignment (system modelling, database design and Git/GitHub practice).

## Features
- Staff login with role based menus (Librarian and Administrator)
- Book catalogue: add, search and delete books, with authors and categories
- Member management: register, search, suspend and renew members
- Issue and return books with automatic due dates and stock update
- Late fine calculation and fine payment
- Reservation of books that are not available
- Reports: issued books, overdue books, most borrowed books and fines

## Modules
| Module | File | Purpose |
|---|---|---|
| M1 Authentication | `src/auth.py` | Login and staff accounts |
| M2 Member Management | `src/members.py` | Member records |
| M3 Book Catalogue | `src/books.py` | Books, authors, categories |
| M4 Circulation | `src/circulation.py` | Issue and return |
| M5 Fine Management | `src/fines.py` | Fines and payments |
| M6 Reservation | `src/reservation.py` | Reservations |
| M7 Reports | `src/reports.py` | Reports |

## Folder structure
```
src/        application code (main.py is the entry point)
database/   library_db.sql (schema) and library_db.mwb (MySQL Workbench model)
docs/       diagrams and report
tests/      unit tests
```

## Setup
1. Install Python 3.9 or newer and MySQL Server 8.0.
2. Create the database: open `database/library_db.sql` in MySQL Workbench and run it.
3. Install the connector: `pip install -r requirements.txt`
4. Set your MySQL password: `set LMS_DB_PASSWORD=yourpassword` (Windows) or
   `export LMS_DB_PASSWORD=yourpassword` (Linux/Mac). Other settings are in `src/config.py`.
5. Create the first administrator: `python src/main.py --create-admin`
6. Start the program: `python src/main.py`

## Business rules
Loan period 14 days. Borrowing limit 3 books (student), 5 (faculty), 2 (public). Fine Rs. 2 per late day.

## Tests
`python -m unittest discover tests`

## Team
- Member 1: authentication, book catalogue, fines
- Member 2: members, circulation, reservations
- Both: reports

## Reporting a bug
Open an issue in this repository with the steps to reproduce it.

# first_project
