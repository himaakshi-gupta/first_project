"""Module M1: Authentication of staff members."""
import hashlib
import hmac
import os
from datetime import date

import db


def hash_password(password, salt=None):
    """Return 'salt$hash' for a password using PBKDF2."""
    salt = salt or os.urandom(16).hex()
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 100_000).hex()
    return f"{salt}${digest}"


def verify_password(password, stored):
    """Check a password against a stored 'salt$hash' value."""
    salt, _ = stored.split("$", 1)
    return hmac.compare_digest(hash_password(password, salt), stored)


def create_staff(full_name, email, role, username, password):
    """Add a new staff account. Role must be 'Librarian' or 'Administrator'."""
    if role not in ("Librarian", "Administrator"):
        raise ValueError("Role must be Librarian or Administrator.")
    if len(password) < 6:
        raise ValueError("Password must have at least 6 characters.")
    return db.execute(
        "INSERT INTO staff (full_name, email, role, username, password_hash, hire_date) "
        "VALUES (%s, %s, %s, %s, %s, %s)",
        (full_name, email, role, username, hash_password(password), date.today()),
    )


def login(username, password):
    """Return the staff record if the login is correct, otherwise None."""
    staff = db.fetch_one("SELECT * FROM staff WHERE username = %s", (username,))
    if staff and verify_password(password, staff["password_hash"]):
        return staff
    return None


def is_admin(staff):
    return staff["role"] == "Administrator"
