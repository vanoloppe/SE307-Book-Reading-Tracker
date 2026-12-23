"""
storage.py - CSV data storage helpers for SE307-51: Book Reading Tracker.

Provides load/save functions using pandas and a seed_sample_data() function
to create realistic sample CSV files when they do not exist yet.
"""

from pathlib import Path
import pandas as pd

# Project paths (always resolve relative to this file's location)
DATA_DIR = Path(__file__).resolve().parent.parent / "data"
BOOKS_FILE = DATA_DIR / "books.csv"
LOGS_FILE = DATA_DIR / "reading_logs.csv"
GOALS_FILE = DATA_DIR / "goals.csv"

# Expected column schemas
BOOKS_COLUMNS = [
    "id",
    "title",
    "author",
    "genre",
    "total_pages",
    "pages_read",
    "status",
    "format",
    "owned",
    "start_date",
    "end_date",
    "rating",
    "note",
    "is_favorite",
]

LOGS_COLUMNS = [
    "log_id",
    "date",
    "book_id",
    "pages_read",
    "duration_minutes",
]

GOALS_COLUMNS = [
    "year",
    "target_books",
]


def _ensure_data_dir() -> None:
    """Create the data/ directory if it does not exist."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)


def load_books() -> pd.DataFrame:
    """Load books from data/books.csv. Returns an empty DataFrame if missing."""
    if not BOOKS_FILE.exists():
        return pd.DataFrame(columns=BOOKS_COLUMNS)
    df = pd.read_csv(BOOKS_FILE)
    return df


def save_books(df: pd.DataFrame) -> None:
    """Save the books DataFrame to data/books.csv."""
    _ensure_data_dir()
    df.to_csv(BOOKS_FILE, index=False)


def load_logs() -> pd.DataFrame:
    """Load reading sessions from data/reading_logs.csv. Returns an empty DataFrame if missing."""
    if not LOGS_FILE.exists():
        return pd.DataFrame(columns=LOGS_COLUMNS)
    df = pd.read_csv(LOGS_FILE)
    return df


def save_logs(df: pd.DataFrame) -> None:
    """Save the reading logs DataFrame to data/reading_logs.csv."""
    _ensure_data_dir()
    df.to_csv(LOGS_FILE, index=False)


def load_goals() -> pd.DataFrame:
    """Load annual reading goals from data/goals.csv. Returns an empty DataFrame if missing."""
    if not GOALS_FILE.exists():
        return pd.DataFrame(columns=GOALS_COLUMNS)
    df = pd.read_csv(GOALS_FILE)
    return df


def save_goals(df: pd.DataFrame) -> None:
    """Save the annual reading goals DataFrame to data/goals.csv."""
    _ensure_data_dir()
    df.to_csv(GOALS_FILE, index=False)


def seed_sample_data() -> None:
    """
    Generate realistic sample CSV files if they are missing.

    Creates:
    - data/books.csv with 14 books across 2024-2026 (max 3 favorites)
    - data/reading_logs.csv with 25 reading sessions
    - data/goals.csv with targets for 2024, 2025, and 2026
    """
    _ensure_data_dir()

    if not BOOKS_FILE.exists():
        sample_books = [
            {
                "id": 1,
                "title": "Dune",
                "author": "Frank Herbert",
                "genre": "Sci-Fi",
                "total_pages": 688,
                "pages_read": 688,
                "status": "Completed",
                "format": "Physical",
                "owned": True,
                "start_date": "2024-01-10",
                "end_date": "2024-02-18",
                "rating": 5,
                "note": "Incredible world-building.",
                "is_favorite": True,
            },
            {
                "id": 2,
                "title": "Atomic Habits",
                "author": "James Clear",
                "genre": "Self-Help",
                "total_pages": 320,
                "pages_read": 320,
                "status": "Completed",
                "format": "Digital",
                "owned": True,
                "start_date": "2024-03-05",
                "end_date": "2024-03-29",
                "rating": 4,
                "note": "Practical tips for daily routines.",
                "is_favorite": False,
            },
            {
                "id": 3,
                "title": "The Silent Patient",
                "author": "Alex Michaelides",
                "genre": "Mystery",
                "total_pages": 336,
                "pages_read": 336,
                "status": "Completed",
                "format": "Physical",
                "owned": False,
                "start_date": "2024-05-12",
                "end_date": "2024-06-02",
                "rating": 4,
                "note": "Did not see that twist coming.",
                "is_favorite": False,
            },
            {
                "id": 4,
                "title": "Sapiens",
                "author": "Yuval Noah Harari",
                "genre": "History",
                "total_pages": 498,
                "pages_read": 498,
                "status": "Completed",
                "format": "Digital",
                "owned": True,
                "start_date": "2024-08-01",
                "end_date": "2024-09-14",
                "rating": 5,
                "note": "Changed how I view human history.",
                "is_favorite": False,
            },
            {
                "id": 5,
                "title": "The Hobbit",
                "author": "J.R.R. Tolkien",
                "genre": "Fantasy",
                "total_pages": 310,
                "pages_read": 310,
                "status": "Completed",
                "format": "Physical",
                "owned": True,
                "start_date": "2025-01-08",
                "end_date": "2025-02-03",
                "rating": 5,
                "note": "A cozy and timeless adventure.",
                "is_favorite": True,
            },
            {
                "id": 6,
                "title": "1984",
                "author": "George Orwell",
                "genre": "Classic",
                "total_pages": 328,
                "pages_read": 328,
                "status": "Completed",
                "format": "Physical",
                "owned": True,
                "start_date": "2025-03-10",
                "end_date": "2025-04-01",
                "rating": 5,
                "note": "Chilling and still relevant today.",
                "is_favorite": False,
            },
            {
                "id": 7,
                "title": "Educated",
                "author": "Tara Westover",
                "genre": "Biography",
                "total_pages": 352,
                "pages_read": 352,
                "status": "Completed",
                "format": "Digital",
                "owned": False,
                "start_date": "2025-06-15",
                "end_date": "2025-07-20",
                "rating": 4,
                "note": "Inspiring and emotional memoir.",
                "is_favorite": False,
            },
            {
                "id": 8,
                "title": "Project Hail Mary",
                "author": "Andy Weir",
                "genre": "Sci-Fi",
                "total_pages": 496,
                "pages_read": 496,
                "status": "Completed",
                "format": "Digital",
                "owned": True,
                "start_date": "2025-10-02",
                "end_date": "2025-11-05",
                "rating": 5,
                "note": "Funny, clever, and heartwarming.",
                "is_favorite": True,
            },
            {
                "id": 9,
                "title": "The Alchemist",
                "author": "Paulo Coelho",
                "genre": "Fiction",
                "total_pages": 208,
                "pages_read": 208,
                "status": "Completed",
                "format": "Physical",
                "owned": True,
                "start_date": "2026-01-12",
                "end_date": "2026-01-25",
                "rating": 4,
                "note": "Short and easy to read.",
                "is_favorite": False,
            },
            {
                "id": 10,
                "title": "Thinking, Fast and Slow",
                "author": "Daniel Kahneman",
                "genre": "Non-Fiction",
                "total_pages": 499,
                "pages_read": 240,
                "status": "Reading",
                "format": "Physical",
                "owned": True,
                "start_date": "2026-02-10",
                "end_date": "",
                "rating": None,
                "note": "Dense but very insightful.",
                "is_favorite": False,
            },
            {
                "id": 11,
                "title": "And Then There Were None",
                "author": "Agatha Christie",
                "genre": "Mystery",
                "total_pages": 272,
                "pages_read": 165,
                "status": "Reading",
                "format": "Digital",
                "owned": True,
                "start_date": "2026-03-04",
                "end_date": "",
                "rating": None,
                "note": "Gripping mystery so far.",
                "is_favorite": False,
            },
            {
                "id": 12,
                "title": "The Name of the Wind",
                "author": "Patrick Rothfuss",
                "genre": "Fantasy",
                "total_pages": 662,
                "pages_read": 120,
                "status": "Reading",
                "format": "Physical",
                "owned": False,
                "start_date": "2026-04-01",
                "end_date": "",
                "rating": None,
                "note": "Great storytelling and prose.",
                "is_favorite": False,
            },
            {
                "id": 13,
                "title": "Clean Code",
                "author": "Robert C. Martin",
                "genre": "Non-Fiction",
                "total_pages": 464,
                "pages_read": 0,
                "status": "Want to Read",
                "format": "Digital",
                "owned": True,
                "start_date": "",
                "end_date": "",
                "rating": None,
                "note": "Recommended for software courses.",
                "is_favorite": False,
            },
            {
                "id": 14,
                "title": "To Kill a Mockingbird",
                "author": "Harper Lee",
                "genre": "Classic",
                "total_pages": 336,
                "pages_read": 0,
                "status": "Want to Read",
                "format": "Physical",
                "owned": False,
                "start_date": "",
                "end_date": "",
                "rating": None,
                "note": "On my summer reading list.",
                "is_favorite": False,
            },
        ]
        save_books(pd.DataFrame(sample_books, columns=BOOKS_COLUMNS))

    if not LOGS_FILE.exists():
        sample_logs = [
            {"log_id": 1, "date": "2024-01-10", "book_id": 1, "pages_read": 65, "duration_minutes": 75},
            {"log_id": 2, "date": "2024-01-18", "book_id": 1, "pages_read": 80, "duration_minutes": 90},
            {"log_id": 3, "date": "2024-02-02", "book_id": 1, "pages_read": 110, "duration_minutes": 120},
            {"log_id": 4, "date": "2024-02-18", "book_id": 1, "pages_read": 95, "duration_minutes": 100},
            {"log_id": 5, "date": "2024-03-08", "book_id": 2, "pages_read": 55, "duration_minutes": 50},
            {"log_id": 6, "date": "2024-03-21", "book_id": 2, "pages_read": 70, "duration_minutes": 65},
            {"log_id": 7, "date": "2024-05-15", "book_id": 3, "pages_read": 90, "duration_minutes": 80},
            {"log_id": 8, "date": "2024-06-02", "book_id": 3, "pages_read": 85, "duration_minutes": 75},
            {"log_id": 9, "date": "2024-08-05", "book_id": 4, "pages_read": 60, "duration_minutes": 70},
            {"log_id": 10, "date": "2024-08-22", "book_id": 4, "pages_read": 75, "duration_minutes": 85},
            {"log_id": 11, "date": "2024-09-14", "book_id": 4, "pages_read": 80, "duration_minutes": 90},
            {"log_id": 12, "date": "2025-01-11", "book_id": 5, "pages_read": 70, "duration_minutes": 65},
            {"log_id": 13, "date": "2025-01-25", "book_id": 5, "pages_read": 95, "duration_minutes": 90},
            {"log_id": 14, "date": "2025-03-14", "book_id": 6, "pages_read": 85, "duration_minutes": 80},
            {"log_id": 15, "date": "2025-03-28", "book_id": 6, "pages_read": 100, "duration_minutes": 95},
            {"log_id": 16, "date": "2025-06-20", "book_id": 7, "pages_read": 65, "duration_minutes": 60},
            {"log_id": 17, "date": "2025-07-12", "book_id": 7, "pages_read": 88, "duration_minutes": 85},
            {"log_id": 18, "date": "2025-10-08", "book_id": 8, "pages_read": 120, "duration_minutes": 110},
            {"log_id": 19, "date": "2025-10-24", "book_id": 8, "pages_read": 105, "duration_minutes": 95},
            {"log_id": 20, "date": "2026-01-15", "book_id": 9, "pages_read": 90, "duration_minutes": 75},
            {"log_id": 21, "date": "2026-01-25", "book_id": 9, "pages_read": 118, "duration_minutes": 100},
            {"log_id": 22, "date": "2026-02-14", "book_id": 10, "pages_read": 50, "duration_minutes": 65},
            {"log_id": 23, "date": "2026-03-01", "book_id": 10, "pages_read": 45, "duration_minutes": 55},
            {"log_id": 24, "date": "2026-03-10", "book_id": 11, "pages_read": 75, "duration_minutes": 60},
            {"log_id": 25, "date": "2026-04-05", "book_id": 12, "pages_read": 60, "duration_minutes": 70},
        ]
        save_logs(pd.DataFrame(sample_logs, columns=LOGS_COLUMNS))

    if not GOALS_FILE.exists():
        sample_goals = [
            {"year": 2024, "target_books": 5},
            {"year": 2025, "target_books": 5},
            {"year": 2026, "target_books": 6},
        ]
        save_goals(pd.DataFrame(sample_goals, columns=GOALS_COLUMNS))
