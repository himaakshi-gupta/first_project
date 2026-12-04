"""Module M2: Member management."""
from datetime import date, timedelta

import db


def register_member(full_name, email, member_type, phone=None, address=None, valid_days=365):
    """Register a member. The membership is valid for one year by default."""
    if member_type not in ("Student", "Faculty", "Public"):
        raise ValueError("Member type must be Student, Faculty or Public.")
    if "@" not in email:
        raise ValueError("Please enter a valid email address.")
    today = date.today()
    return db.execute(
        "INSERT INTO member (full_name, email, phone, address, member_type, join_date, expiry_date, status) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s, 'Active')",
        (full_name, email, phone, address, member_type, today, today + timedelta(days=valid_days)),
    )


def get_member(member_id):
    return db.fetch_one("SELECT * FROM member WHERE member_id = %s", (member_id,))


def search_members(keyword):
    like = f"%{keyword}%"
    return db.fetch_all("SELECT member_id, full_name, email, member_type, status, expiry_date FROM member "
                        "WHERE full_name LIKE %s OR email LIKE %s OR phone LIKE %s ORDER BY full_name",
                        (like, like, like))


def update_member(member_id, **fields):
    allowed = {"full_name", "email", "phone", "address", "member_type"}
    bad = set(fields) - allowed
    if bad:
        raise ValueError(f"Cannot update: {', '.join(sorted(bad))}")
    if not fields:
        return
    sets = ", ".join(f"{name} = %s" for name in fields)
    db.execute(f"UPDATE member SET {sets} WHERE member_id = %s", (*fields.values(), member_id))


def set_status(member_id, status):
    if status not in ("Active", "Suspended", "Expired"):
        raise ValueError("Status must be Active, Suspended or Expired.")
    db.execute("UPDATE member SET status = %s WHERE member_id = %s", (status, member_id))


def renew_member(member_id, valid_days=365):
    """Extend the membership from today and make the member active again."""
    db.execute("UPDATE member SET expiry_date = %s, status = 'Active' WHERE member_id = %s",
               (date.today() + timedelta(days=valid_days), member_id))
