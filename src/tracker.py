"""
tracker.py - Core book and reading session tracking functions for SE307-51.

Provides functions to add new books and log reading sessions while keeping
data/books.csv and data/reading_logs.csv synchronized via src/storage.py.
"""

from typing import Any
import pandas as pd

try:
    from src.storage import (
        BOOKS_COLUMNS,
        LOGS_COLUMNS,
        load_books,
        save_books,
        load_logs,
        save_logs,
    )
except ImportError:
    from storage import (
        BOOKS_COLUMNS,
        LOGS_COLUMNS,
        load_books,
        save_books,
        load_logs,
        save_logs,
    )

VALID_STATUSES = {"Want to Read", "Reading", "Completed"}


def _next_id(df: pd.DataFrame, column: str) -> int:
    """Return the next integer ID for the given DataFrame column."""
    if df.empty:
        return 1
    return int(df[column].max()) + 1


def add_book(
    title: str,
    author: str,
    genre: str,
    total_pages: int,
    book_format: str,
    owned: bool,
    status: str = "Want to Read",
) -> dict[str, Any]:
    """
    Add a new book to data/books.csv and return the created record.

    Raises ValueError if required text fields are empty, total_pages is not
    positive, or status is not one of 'Want to Read', 'Reading', or 'Completed'.
    """
    clean_title = str(title).strip()
    clean_author = str(author).strip()
    clean_genre = str(genre).strip()
    clean_format = str(book_format).strip()
    clean_status = str(status).strip()

    if not clean_title:
        raise ValueError("Title cannot be empty.")
    if not clean_author:
        raise ValueError("Author cannot be empty.")
    if not clean_genre:
        raise ValueError("Genre cannot be empty.")
    if not clean_format:
        raise ValueError("Book format cannot be empty.")
    if clean_status not in VALID_STATUSES:
        raise ValueError(
            f"Invalid status '{clean_status}'. Must be one of: {', '.join(sorted(VALID_STATUSES))}."
        )

    pages = int(total_pages)
    if pages <= 0:
        raise ValueError("Total pages must be a positive integer.")

    books_df = load_books()
    new_book = {
        "id": _next_id(books_df, "id"),
        "title": clean_title,
        "author": clean_author,
        "genre": clean_genre,
        "total_pages": pages,
        "pages_read": pages if clean_status == "Completed" else 0,
        "status": clean_status,
        "format": clean_format,
        "owned": bool(owned),
        "start_date": "",
        "end_date": "",
        "rating": None,
        "note": "",
        "is_favorite": False,
    }

    new_row_df = pd.DataFrame([new_book], columns=BOOKS_COLUMNS)
    updated_df = new_row_df if books_df.empty else pd.concat([books_df, new_row_df], ignore_index=True)
    save_books(updated_df)
    return new_book


def log_reading_session(
    book_id: int,
    date: str,
    pages_read: int,
    duration_minutes: int,
) -> dict[str, Any]:
    """
    Log a reading session in data/reading_logs.csv and update the book's progress.

    Updates pages_read (capped at total_pages), sets start_date if unset, and
    transitions status to 'Reading' or 'Completed' (setting end_date) as needed.
    Raises ValueError if inputs are invalid or the book_id does not exist.
    """
    clean_date = str(date).strip()
    if not clean_date:
        raise ValueError("Date cannot be empty.")

    session_pages = int(pages_read)
    if session_pages <= 0:
        raise ValueError("Pages read must be a positive integer.")

    duration = int(duration_minutes)
    if duration <= 0:
        raise ValueError("Duration minutes must be a positive integer.")

    target_book_id = int(book_id)
    books_df = load_books()
    book_mask = books_df["id"] == target_book_id
    if not book_mask.any():
        raise ValueError(f"Book with id {target_book_id} not found.")

    logs_df = load_logs()
    new_log = {
        "log_id": _next_id(logs_df, "log_id"),
        "date": clean_date,
        "book_id": target_book_id,
        "pages_read": session_pages,
        "duration_minutes": duration,
    }

    new_log_df = pd.DataFrame([new_log], columns=LOGS_COLUMNS)
    updated_logs_df = new_log_df if logs_df.empty else pd.concat([logs_df, new_log_df], ignore_index=True)
    save_logs(updated_logs_df)

    # Ensure date columns accept string values even when loaded as all-NaN float columns
    books_df["start_date"] = books_df["start_date"].astype("object")
    books_df["end_date"] = books_df["end_date"].astype("object")

    current_pages = int(books_df.loc[book_mask, "pages_read"].fillna(0).iloc[0])
    total_pages = int(books_df.loc[book_mask, "total_pages"].iloc[0])
    updated_pages = min(current_pages + session_pages, total_pages)
    books_df.loc[book_mask, "pages_read"] = updated_pages

    current_start = books_df.loc[book_mask, "start_date"].iloc[0]
    if pd.isna(current_start) or str(current_start).strip() == "":
        books_df.loc[book_mask, "start_date"] = clean_date

    if updated_pages >= total_pages:
        books_df.loc[book_mask, "status"] = "Completed"
        current_end = books_df.loc[book_mask, "end_date"].iloc[0]
        if pd.isna(current_end) or str(current_end).strip() == "":
            books_df.loc[book_mask, "end_date"] = clean_date
    elif books_df.loc[book_mask, "status"].iloc[0] == "Want to Read":
        books_df.loc[book_mask, "status"] = "Reading"

    save_books(books_df)
    return new_log


def finish_book(
    book_id: int,
    end_date: str,
    rating: int,
    note: str,
    is_favorite: bool = False,
) -> dict[str, Any]:
    """
    Mark a book as completed with an end date, rating (1-5), note (max 250 chars),
    and optional favorite flag (at most 3 favorite books total).

    Raises ValueError if inputs are invalid, the book_id does not exist,
    or marking as favorite would exceed the limit of 3 favorite books.
    """
    clean_end_date = str(end_date).strip()
    if not clean_end_date:
        raise ValueError("End date cannot be empty.")

    if isinstance(rating, bool):
        raise ValueError("Rating must be an integer between 1 and 5.")
    try:
        clean_rating = int(rating)
    except (TypeError, ValueError) as exc:
        raise ValueError("Rating must be an integer between 1 and 5.") from exc
    if isinstance(rating, float) and rating != clean_rating:
        raise ValueError("Rating must be an integer between 1 and 5.")
    if not 1 <= clean_rating <= 5:
        raise ValueError("Rating must be between 1 and 5.")

    clean_note = "" if note is None else str(note).strip()
    if len(clean_note) > 250:
        raise ValueError("Note cannot exceed 250 characters.")

    target_book_id = int(book_id)
    books_df = load_books()
    book_mask = books_df["id"] == target_book_id
    if books_df.empty or not book_mask.any():
        raise ValueError(f"Book with id {target_book_id} not found.")

    favorite_flag = bool(is_favorite)
    if favorite_flag:
        other_favorites = int(
            books_df.loc[~book_mask, "is_favorite"].fillna(False).astype(bool).sum()
        )
        if other_favorites >= 3:
            raise ValueError("Cannot have more than 3 favorite books.")

    books_df["end_date"] = books_df["end_date"].astype("object")
    books_df["note"] = books_df["note"].astype("object")

    total_pages = int(books_df.loc[book_mask, "total_pages"].iloc[0])
    books_df.loc[book_mask, "pages_read"] = total_pages
    books_df.loc[book_mask, "status"] = "Completed"
    books_df.loc[book_mask, "end_date"] = clean_end_date
    books_df.loc[book_mask, "rating"] = clean_rating
    books_df.loc[book_mask, "note"] = clean_note
    books_df.loc[book_mask, "is_favorite"] = favorite_flag

    save_books(books_df)
    return books_df.loc[book_mask].iloc[0].to_dict()


def filter_books(
    df: pd.DataFrame,
    status: Any = None,
    genre: Any = None,
    author: Any = None,
) -> pd.DataFrame:
    """
    Filter a books DataFrame by status, genre, and/or author.

    Matching is case-insensitive; status and genre match exact values, while
    author matches substrings. Returns a filtered copy of the DataFrame.
    """
    filtered = df.copy()
    if filtered.empty:
        return filtered

    if status is not None and str(status).strip():
        clean_status = str(status).strip().casefold()
        filtered = filtered[
            filtered["status"].fillna("").astype(str).str.strip().str.casefold() == clean_status
        ]

    if genre is not None and str(genre).strip():
        clean_genre = str(genre).strip().casefold()
        filtered = filtered[
            filtered["genre"].fillna("").astype(str).str.strip().str.casefold() == clean_genre
        ]

    if author is not None and str(author).strip():
        clean_author = str(author).strip()
        filtered = filtered[
            filtered["author"].fillna("").astype(str).str.contains(
                clean_author, case=False, na=False, regex=False
            )
        ]

    return filtered
