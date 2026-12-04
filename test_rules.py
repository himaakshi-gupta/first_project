"""Unit tests for the business rules. Run with:  python -m unittest discover tests"""
import os
import sys
import unittest
from datetime import date

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import auth
import fines
from config import BORROW_LIMIT, LOAN_DAYS


class FineTests(unittest.TestCase):
    def test_no_fine_when_on_time(self):
        self.assertEqual(fines.calculate_fine_amount(date(2026, 1, 15), date(2026, 1, 15)), 0)

    def test_no_fine_when_early(self):
        self.assertEqual(fines.calculate_fine_amount(date(2026, 1, 15), date(2026, 1, 10)), 0)

    def test_fine_for_late_days(self):
        self.assertEqual(fines.calculate_fine_amount(date(2026, 1, 15), date(2026, 1, 20)), 10)


class RuleTests(unittest.TestCase):
    def test_loan_period(self):
        self.assertEqual(LOAN_DAYS, 14)

    def test_limits(self):
        self.assertEqual((BORROW_LIMIT["Student"], BORROW_LIMIT["Faculty"]), (3, 5))


class PasswordTests(unittest.TestCase):
    def test_correct_password(self):
        stored = auth.hash_password("secret123")
        self.assertTrue(auth.verify_password("secret123", stored))

    def test_wrong_password(self):
        stored = auth.hash_password("secret123")
        self.assertFalse(auth.verify_password("other", stored))


if __name__ == "__main__":
    unittest.main()
