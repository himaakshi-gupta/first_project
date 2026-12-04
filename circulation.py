"""Module M4: Circulation (issuing and returning books)."""
from datetime import date, timedelta

import db
import fines
from config import BORROW_LIMIT, LOAN_DAYS


def check_eligibility(member_id):
    """Return (True, '') if the member may borrow, else (False, reason)."""
    member = db.fetch_one("SELECT * FROM member WHERE member_id = %s", (member_id,))
    if member is None:
        return False, "Member not found."
    if member["status"] != "Active":
        return False, f"Member is {member['status']}."
    if _as_date(member["expiry_date"]) < date.today():
        return False, "Membership has expired."
    held = db.fetch_one("SELECT COUNT(*) AS c FROM issue WHERE member_id = %s AND return_date IS NULL",
                        (member_id,))["c"]
    if held >= BORROW_LIMIT[member["member_type"]]:
        return False, f"Borrowing limit of {BORROW_LIMIT[member['member_type']]} books reached."
    if fines.unpaid_total(member_id) > 0:
        return False, "Member has an unpaid fine."
    return True, ""


def issue_book(member_id, book_id, staff_id):
    """Issue a book. Returns the issue id and due date."""
    ok, reason = check_eligibility(member_id)
    if not ok:
        raise ValueError(reason)
    book = db.fetch_one("SELECT * FROM book WHERE book_id = %s", (book_id,))
    if book is None:
        raise ValueError("Book not found.")
    if book["available_copies"] < 1:
        raise ValueError("No copy of this book is available. You can reserve it.")
    already = db.fetch_one("SELECT COUNT(*) AS c FROM issue WHERE member_id = %s AND book_id = %s "
                           "AND return_date IS NULL", (member_id, book_id))["c"]
    if already:
        raise ValueError("The member already holds a copy of this book.")

    today = date.today()
    due = today + timedelta(days=LOAN_DAYS)
    with db.transaction() as cur:
        cur.execute("UPDATE book SET available_copies = available_copies - 1 "
                    "WHERE book_id = %s AND available_copies > 0", (book_id,))
        if cur.rowcount == 0:
            raise ValueError("The last copy was just issued to someone else.")
        cur.execute("INSERT INTO issue (book_id, member_id, staff_id, issue_date, due_date, status) "
                    "VALUES (%s, %s, %s, %s, %s, 'Issued')", (book_id, member_id, staff_id, today, due))
        issue_id = cur.lastrowid
    return issue_id, due


def return_book(issue_id):
    """Close an issue, restore stock and create a fine if the book is late."""
    issue = db.fetch_one("SELECT * FROM issue WHERE issue_id = %s", (issue_id,))
    if issue is None:
        raise ValueError("Issue record not found.")
    if issue["return_date"] is not None:
        raise ValueError("This book has already been returned.")

    today = date.today()
    amount = fines.calculate_fine_amount(_as_date(issue["due_date"]), today)
    with db.transaction() as cur:
        cur.execute("UPDATE issue SET return_date = %s, status = 'Returned' WHERE issue_id = %s",
                    (today, issue_id))
        cur.execute("UPDATE book SET available_copies = available_copies + 1 WHERE book_id = %s",
                    (issue["book_id"],))
        if amount > 0:
            fines.record_fine(cur, issue_id, amount, today)
    return amount


def mark_overdue():
    """Set the status of late, unreturned issues to Overdue."""
    db.execute("UPDATE issue SET status = 'Overdue' WHERE return_date IS NULL AND due_date < %s", (date.today(),))


def member_history(member_id):
    return db.fetch_all(
        "SELECT i.issue_id, b.title, i.issue_date, i.due_date, i.return_date, i.status "
        "FROM issue i JOIN book b ON b.book_id = i.book_id WHERE i.member_id = %s "
        "ORDER BY i.issue_date DESC", (member_id,))


def _as_date(value):
    """MySQL returns date objects, but this keeps the code safe if a string is given."""
    return value if isinstance(value, date) else date.fromisoformat(str(value))
