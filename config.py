"""Configuration and business rules for the Library Management System."""
import os

# Database connection settings. Change them here or set environment variables.
DB_CONFIG = {
    "host": os.getenv("LMS_DB_HOST", "localhost"),
    "port": int(os.getenv("LMS_DB_PORT", "3306")),
    "user": os.getenv("LMS_DB_USER", "root"),
    "password": os.getenv("LMS_DB_PASSWORD", ""),
    "database": os.getenv("LMS_DB_NAME", "library_db"),
}

# Business rules agreed in Section 2.5 of the report.
LOAN_DAYS = 14                 # number of days a book can be kept
FINE_PER_DAY = 2               # fine in rupees for each late day
BORROW_LIMIT = {               # maximum books a member can hold at one time
    "Student": 3,
    "Faculty": 5,
    "Public": 2,
}
