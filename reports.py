"""Module M7: Reports."""
from datetime import date

import db


def issued_books():
    return db.fetch_all(
        "SELECT i.issue_id, b.title, m.full_name, i.issue_date, i.due_date FROM issue i "
        "JOIN book b ON b.book_id = i.book_id JOIN member m ON m.member_id = i.member_id "
        "WHERE i.return_date IS NULL ORDER BY i.due_date")


def overdue_books():
    return db.fetch_all(
        "SELECT i.issue_id, b.title, m.full_name, m.phone, i.due_date FROM issue i "
        "JOIN book b ON b.book_id = i.book_id JOIN member m ON m.member_id = i.member_id "
        "WHERE i.return_date IS NULL AND i.due_date < %s ORDER BY i.due_date", (date.today(),))


def fines_collected():
    row = db.fetch_one("SELECT COALESCE(SUM(amount), 0) AS total FROM fine WHERE payment_status = 'Paid'")
    return row["total"]


def fines_pending():
    row = db.fetch_one("SELECT COALESCE(SUM(amount), 0) AS total FROM fine WHERE payment_status = 'Unpaid'")
    return row["total"]


def most_borrowed(limit=5):
    return db.fetch_all(
        "SELECT b.title, COUNT(*) AS times_issued FROM issue i JOIN book b ON b.book_id = i.book_id "
        "GROUP BY b.book_id, b.title ORDER BY times_issued DESC, b.title LIMIT %s", (limit,))
