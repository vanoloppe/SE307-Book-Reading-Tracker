"""
stats.py - Reading speed, period summaries, and yearly goal analytics for SE307-51.

Operates on pandas DataFrames following the CSV schemas defined in src/storage.py:
- books: id, title, author, genre, total_pages, pages_read, status, format,
         owned, start_date, end_date, rating, note, is_favorite
- reading_logs: log_id, date, book_id, pages_read, duration_minutes
- goals: year, target_books
"""

from typing import Any
import pandas as pd

VALID_PERIODS = {"weekly", "monthly", "yearly"}

PERIOD_SUMMARY_COLUMNS = [
    "period",
    "total_pages",
    "total_duration_hours",
    "reading_speed_pph",
    "books_read",
]

YEARLY_GOALS_COLUMNS = [
    "year",
    "completed_books",
    "target_books",
    "remaining_books",
    "completion_pct",
    "goal_met",
]


def calculate_reading_speed(logs_df: pd.DataFrame, book_id: Any = None) -> float:
    """
    Calculate average reading speed in pages per hour (overall or for one book).

    Returns 0.0 when logs_df is empty, the book has no logs, or total duration
    is not positive. Raises ValueError if book_id is not a valid integer.
    """
    if logs_df is None or logs_df.empty:
        return 0.0

    df = logs_df.copy()
    if book_id is not None:
        if isinstance(book_id, bool):
            raise ValueError("book_id must be an integer.")
        target_book_id = int(book_id)
        df = df[pd.to_numeric(df["book_id"], errors="coerce") == target_book_id]

    if df.empty:
        return 0.0

    total_pages = float(pd.to_numeric(df["pages_read"], errors="coerce").fillna(0).sum())
    total_minutes = float(pd.to_numeric(df["duration_minutes"], errors="coerce").fillna(0).sum())
    if total_minutes <= 0:
        return 0.0

    total_hours = total_minutes / 60.0
    return round(total_pages / total_hours, 2)


def get_period_summary(
    logs_df: pd.DataFrame,
    books_df: pd.DataFrame,
    period: str = "monthly",
) -> pd.DataFrame:
    """
    Summarize reading activity grouped by weekly, monthly, or yearly periods.

    Returns a chronologically sorted DataFrame with columns:
    period, total_pages, total_duration_hours, reading_speed_pph, and books_read
    (a sorted list of unique book titles read in each period).
    Raises ValueError if period is not one of 'weekly', 'monthly', or 'yearly'.
    """
    clean_period = str(period).strip().lower()
    if clean_period not in VALID_PERIODS:
        raise ValueError(
            f"Invalid period '{period}'. Must be one of: 'weekly', 'monthly', 'yearly'."
        )

    if logs_df is None or logs_df.empty:
        return pd.DataFrame(columns=PERIOD_SUMMARY_COLUMNS)

    df = logs_df.copy()
    df["_parsed_date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["_parsed_date"])
    if df.empty:
        return pd.DataFrame(columns=PERIOD_SUMMARY_COLUMNS)

    if clean_period == "weekly":
        iso = df["_parsed_date"].dt.isocalendar()
        df["_period"] = (
            iso["year"].astype(int).astype(str)
            + "-W"
            + iso["week"].astype(int).astype(str).str.zfill(2)
        )
    elif clean_period == "monthly":
        df["_period"] = df["_parsed_date"].dt.strftime("%Y-%m")
    else:
        df["_period"] = df["_parsed_date"].dt.strftime("%Y")

    # Build a lookup mapping book_id -> title from books_df
    title_map: dict[int, str] = {}
    if books_df is not None and not books_df.empty and {"id", "title"}.issubset(books_df.columns):
        valid_books = books_df.copy()
        valid_books["_book_id"] = pd.to_numeric(valid_books["id"], errors="coerce")
        valid_books = valid_books.dropna(subset=["_book_id"])
        for _, row in valid_books.iterrows():
            bid = int(row["_book_id"])
            raw_title = row["title"]
            clean_title = "" if pd.isna(raw_title) else str(raw_title).strip()
            title_map[bid] = clean_title if clean_title else f"Book #{bid}"

    df["_pages"] = pd.to_numeric(df["pages_read"], errors="coerce").fillna(0)
    df["_minutes"] = pd.to_numeric(df["duration_minutes"], errors="coerce").fillna(0)
    df["_book_id"] = pd.to_numeric(df["book_id"], errors="coerce")

    rows: list[dict[str, Any]] = []
    for period_label, group in df.groupby("_period", sort=True):
        total_pages = float(group["_pages"].sum())
        total_minutes = float(group["_minutes"].sum())
        total_hours = total_minutes / 60.0
        speed_pph = round(total_pages / total_hours, 2) if total_hours > 0 else 0.0

        book_titles = set()
        for raw_bid in group["_book_id"].dropna():
            bid = int(raw_bid)
            book_titles.add(title_map.get(bid, f"Book #{bid}"))

        rows.append(
            {
                "period": str(period_label),
                "total_pages": int(round(total_pages)),
                "total_duration_hours": round(total_hours, 2),
                "reading_speed_pph": speed_pph,
                "books_read": sorted(book_titles),
            }
        )

    return pd.DataFrame(rows, columns=PERIOD_SUMMARY_COLUMNS)


def get_yearly_goals_summary(
    books_df: pd.DataFrame,
    goals_df: pd.DataFrame,
) -> pd.DataFrame:
    """
    Compare completed books against annual reading targets across years.

    Includes all years present in goals_df or having completed books with a valid
    end_date in books_df, sorted chronologically. Returns a DataFrame with columns:
    year, completed_books, target_books, remaining_books, completion_pct, goal_met.
    """
    completed_counts: dict[int, int] = {}
    if books_df is not None and not books_df.empty:
        completed_mask = (
            books_df["status"].fillna("").astype(str).str.strip().str.casefold() == "completed"
        )
        completed_books = books_df.loc[completed_mask].copy()
        if not completed_books.empty:
            end_dates = pd.to_datetime(completed_books["end_date"], errors="coerce").dropna()
            for year, count in end_dates.dt.year.value_counts().items():
                completed_counts[int(year)] = int(count)

    targets: dict[int, int] = {}
    if goals_df is not None and not goals_df.empty:
        valid_goals = goals_df.copy()
        valid_goals["_year"] = pd.to_numeric(valid_goals["year"], errors="coerce")
        valid_goals["_target"] = pd.to_numeric(valid_goals["target_books"], errors="coerce")
        valid_goals = valid_goals.dropna(subset=["_year", "_target"])
        for _, row in valid_goals.iterrows():
            targets[int(row["_year"])] = int(row["_target"])

    all_years = sorted(set(completed_counts.keys()) | set(targets.keys()))
    if not all_years:
        return pd.DataFrame(columns=YEARLY_GOALS_COLUMNS)

    rows: list[dict[str, Any]] = []
    for year in all_years:
        completed = completed_counts.get(year, 0)
        target = targets.get(year)
        if target is None:
            remaining = None
            completion_pct = None
            goal_met = None
        else:
            remaining = max(target - completed, 0)
            completion_pct = round((completed / target) * 100.0, 2) if target > 0 else 0.0
            goal_met = completed >= target

        rows.append(
            {
                "year": year,
                "completed_books": completed,
                "target_books": target,
                "remaining_books": remaining,
                "completion_pct": completion_pct,
                "goal_met": goal_met,
            }
        )

    return pd.DataFrame(rows, columns=YEARLY_GOALS_COLUMNS)
