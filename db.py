"""Database helper functions used by every module."""
from contextlib import contextmanager

from config import DB_CONFIG


def get_connection():
    """Open a new connection to the MySQL database."""
    import mysql.connector  # imported here so tests can run without MySQL
    return mysql.connector.connect(**DB_CONFIG)


def fetch_all(sql, params=()):
    """Run a SELECT query and return all rows as a list of dictionaries."""
    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(sql, params)
        return cur.fetchall()
    finally:
        conn.close()


def fetch_one(sql, params=()):
    """Run a SELECT query and return the first row, or None."""
    rows = fetch_all(sql, params)
    return rows[0] if rows else None


def execute(sql, params=()):
    """Run an INSERT, UPDATE or DELETE and return the new row id."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(sql, params)
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


@contextmanager
def transaction():
    """Group several statements so that they succeed or fail together."""
    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        yield cur
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
