"""Module M5: Fine management."""
from datetime import date

import db
from config import FINE_PER_DAY


def calculate_fine_amount(due_date, return_date, per_day=FINE_PER_DAY):
    """Return the fine for a book returned after its due date, otherwise 0."""
    late_days = (return_date - due_date).days
    return late_days * per_day if late_days > 0 else 0


def record_fine(cursor, issue_id, amount, fine_date):
    """Create the fine record. Called inside the return transaction."""
    cursor.execute("INSERT INTO fine (issue_id, amount, fine_date, payment_status) VALUES (%s, %s, %s, 'Unpaid')",
                   (issue_id, amount, fine_date))


def unpaid_total(member_id):
    """Total unpaid fine of a member."""
    row = db.fetch_one(
        "SELECT COALESCE(SUM(f.amount), 0) AS total FROM fine f JOIN issue i ON i.issue_id = f.issue_id "
        "WHERE i.member_id = %s AND f.payment_status = 'Unpaid'", (member_id,))
    return row["total"]


def list_unpaid(member_id):
    return db.fetch_all(
        "SELECT f.fine_id, f.issue_id, f.amount, f.fine_date FROM fine f JOIN issue i ON i.issue_id = f.issue_id "
        "WHERE i.member_id = %s AND f.payment_status = 'Unpaid'", (member_id,))


def pay_fine(fine_id):
    """Mark a fine as paid today."""
    db.execute("UPDATE fine SET payment_status = 'Paid', paid_date = %s "
               "WHERE fine_id = %s AND payment_status = 'Unpaid'", (date.today(), fine_id))
