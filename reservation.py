"""Module M6: Book reservation."""
from datetime import date

import db


def reserve_book(member_id, book_id):
    """Reserve a book that has no available copy."""
    book = db.fetch_one("SELECT available_copies FROM book WHERE book_id = %s", (book_id,))
    if book is None:
        raise ValueError("Book not found.")
    if book["available_copies"] > 0:
        raise ValueError("A copy is available now, so it can be issued directly.")
    exists = db.fetch_one("SELECT COUNT(*) AS c FROM reservation WHERE member_id = %s AND book_id = %s "
                          "AND status = 'Pending'", (member_id, book_id))["c"]
    if exists:
        raise ValueError("The member already has a pending reservation for this book.")
    return db.execute("INSERT INTO reservation (book_id, member_id, reservation_date, status) "
                      "VALUES (%s, %s, %s, 'Pending')", (book_id, member_id, date.today()))


def cancel_reservation(reservation_id):
    db.execute("UPDATE reservation SET status = 'Cancelled' WHERE reservation_id = %s AND status = 'Pending'",
               (reservation_id,))


def fulfil_next(book_id):
    """Mark the oldest pending reservation of a book as fulfilled and return it."""
    row = db.fetch_one("SELECT * FROM reservation WHERE book_id = %s AND status = 'Pending' "
                       "ORDER BY reservation_date, reservation_id", (book_id,))
    if row:
        db.execute("UPDATE reservation SET status = 'Fulfilled' WHERE reservation_id = %s",
                   (row["reservation_id"],))
    return row


def pending_for_member(member_id):
    return db.fetch_all("SELECT r.reservation_id, b.title, r.reservation_date FROM reservation r "
                        "JOIN book b ON b.book_id = r.book_id WHERE r.member_id = %s AND r.status = 'Pending'",
                        (member_id,))
