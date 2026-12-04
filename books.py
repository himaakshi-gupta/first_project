"""Module M3: Book catalogue (books, authors, categories, publishers)."""
import db


def add_category(name, description=None):
    return db.execute("INSERT INTO category (category_name, description) VALUES (%s, %s)", (name, description))


def add_publisher(name, city=None, email=None):
    return db.execute("INSERT INTO publisher (publisher_name, city, contact_email) VALUES (%s, %s, %s)",
                      (name, city, email))


def add_author(name, nationality=None):
    return db.execute("INSERT INTO author (author_name, nationality) VALUES (%s, %s)", (name, nationality))


def add_book(isbn, title, total_copies, category_id, publisher_id=None, edition=None,
             year=None, shelf=None, author_ids=()):
    """Insert a book and link it to its authors."""
    if total_copies < 1:
        raise ValueError("A book must have at least one copy.")
    if len(isbn) != 13 or not isbn.isdigit():
        raise ValueError("ISBN must have exactly 13 digits.")
    book_id = db.execute(
        "INSERT INTO book (isbn, title, edition, publication_year, total_copies, available_copies, "
        "shelf_location, category_id, publisher_id) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)",
        (isbn, title, edition, year, total_copies, total_copies, shelf, category_id, publisher_id),
    )
    for author_id in author_ids:
        db.execute("INSERT INTO book_author (book_id, author_id) VALUES (%s, %s)", (book_id, author_id))
    return book_id


def update_book(book_id, **fields):
    """Update allowed fields of a book, for example title='New title'."""
    allowed = {"title", "edition", "publication_year", "shelf_location", "category_id", "publisher_id"}
    bad = set(fields) - allowed
    if bad:
        raise ValueError(f"Cannot update: {', '.join(sorted(bad))}")
    if not fields:
        return
    sets = ", ".join(f"{name} = %s" for name in fields)
    db.execute(f"UPDATE book SET {sets} WHERE book_id = %s", (*fields.values(), book_id))


def add_copies(book_id, count):
    """Increase both total and available copies after new stock arrives."""
    if count <= 0:
        raise ValueError("Number of additional copies must be positive.")

    db.execute("UPDATE book SET total_copies = total_copies + %s, available_copies = available_copies + %s "
               "WHERE book_id = %s", (count, count, book_id))

def delete_book(book_id):
    """Delete a book only if it has never been issued."""
    used = db.fetch_one("SELECT COUNT(*) AS c FROM issue WHERE book_id = %s", (book_id,))
    if used["c"] > 0:
        raise ValueError("This book has issue records and cannot be deleted.")
    db.execute("DELETE FROM book WHERE book_id = %s", (book_id,))


def search_books(keyword):
    """Search by title, ISBN, author name or category name."""
    like = f"%{keyword}%"
    return db.fetch_all(
        "SELECT DISTINCT b.book_id, b.isbn, b.title, c.category_name, b.available_copies, b.total_copies "
        "FROM book b JOIN category c ON c.category_id = b.category_id "
        "LEFT JOIN book_author ba ON ba.book_id = b.book_id "
        "LEFT JOIN author a ON a.author_id = ba.author_id "
        "WHERE b.title LIKE %s OR b.isbn LIKE %s OR a.author_name LIKE %s OR c.category_name LIKE %s "
        "ORDER BY b.title",
        (like, like, like, like),
    )


def authors_of(book_id):
    rows = db.fetch_all("SELECT a.author_name FROM author a JOIN book_author ba ON ba.author_id = a.author_id "
                        "WHERE ba.book_id = %s", (book_id,))
    return [r["author_name"] for r in rows]


def get_book(book_id):
    return db.fetch_one("SELECT * FROM book WHERE book_id = %s", (book_id,))


def list_categories():
    return db.fetch_all("SELECT * FROM category ORDER BY category_name")
