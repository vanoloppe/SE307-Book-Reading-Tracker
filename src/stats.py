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


def _completed_group_stats(books_df: pd.DataFrame, group_col: str) -> pd.DataFrame:
    """
    Aggregate completed book count and total pages grouped by a single column.
    """
    columns = [group_col, "completed_books", "total_pages"]
    if books_df is None or books_df.empty or group_col not in books_df.columns:
        return pd.DataFrame(columns=columns)

    completed_mask = (
        books_df["status"].fillna("").astype(str).str.strip().str.casefold() == "completed"
    )
    completed = books_df.loc[completed_mask].copy()
    if completed.empty:
        return pd.DataFrame(columns=columns)

    completed["_group"] = completed[group_col].fillna("").astype(str).str.strip()
    completed = completed[completed["_group"] != ""]
    if completed.empty:
        return pd.DataFrame(columns=columns)

    completed["_pages"] = pd.to_numeric(completed["total_pages"], errors="coerce").fillna(0)

    rows: list[dict[str, Any]] = []
    for label, group in completed.groupby("_group", sort=False):
        rows.append(
            {
                group_col: str(label),
                "completed_books": int(len(group)),
                "total_pages": int(round(float(group["_pages"].sum()))),
            }
        )

    result = pd.DataFrame(rows, columns=columns)
    return result.sort_values(
        by=["completed_books", "total_pages", group_col],
        ascending=[False, False, True],
    ).reset_index(drop=True)


def stats_by_genre(books_df: pd.DataFrame) -> pd.DataFrame:
    """
    Return completed book count and total pages per genre, sorted by count descending.
    """
    return _completed_group_stats(books_df, "genre")


def stats_by_author(books_df: pd.DataFrame) -> pd.DataFrame:
    """
    Return completed book count and total pages per author, sorted by count descending.
    """
    return _completed_group_stats(books_df, "author")


def top_3_genres(books_df: pd.DataFrame) -> pd.DataFrame:
    """
    Return the top 3 most read genres by completed book count (or fewer if unavailable).
    """
    return stats_by_genre(books_df).head(3).reset_index(drop=True)


def get_profile_snapshot(
    books_df: pd.DataFrame,
    logs_df: pd.DataFrame,
    goals_df: pd.DataFrame,
    year: int = 2026,
) -> dict[str, Any]:
    """
    Build a summary dictionary of the user's reading profile and yearly goal progress.

    Includes top 3 favorite books, all-time completed count, currently reading book,
    overall reading speed (pages/hour), top 3 genres, owned count,
    completed/want-to-read counts, and goal progress for the given year.
    """
    target_year = int(year)

    favorites: list[dict[str, Any]] = []
    completed_count = 0
    want_to_read_count = 0
    owned_count = 0
    current_book: Any = None

    if books_df is not None and not books_df.empty:
        statuses = books_df["status"].fillna("").astype(str).str.strip().str.casefold()
        completed_count = int((statuses == "completed").sum())
        want_to_read_count = int((statuses == "want to read").sum())

        if "owned" in books_df.columns:
            owned_count = int(books_df["owned"].fillna(False).astype(bool).sum())

        if "is_favorite" in books_df.columns:
            fav_df = books_df[books_df["is_favorite"].fillna(False).astype(bool)].head(3)
            for _, row in fav_df.iterrows():
                rating_val = pd.to_numeric(row.get("rating"), errors="coerce")
                favorites.append(
                    {
                        "id": int(row["id"]) if pd.notna(row.get("id")) else None,
                        "title": str(row.get("title", "")).strip(),
                        "author": str(row.get("author", "")).strip(),
                        "genre": str(row.get("genre", "")).strip(),
                        "rating": int(rating_val) if pd.notna(rating_val) else None,
                    }
                )

        reading_df = books_df[statuses == "reading"].copy()
        if not reading_df.empty:
            if "start_date" in reading_df.columns:
                reading_df["_start_dt"] = pd.to_datetime(
                    reading_df["start_date"], errors="coerce"
                )
                reading_df = reading_df.sort_values(
                    by="_start_dt", ascending=False, na_position="last"
                )
            row = reading_df.iloc[0]
            raw_pages_read = pd.to_numeric(row.get("pages_read"), errors="coerce")
            pages_read = int(round(float(raw_pages_read))) if pd.notna(raw_pages_read) else 0
            raw_total_pages = pd.to_numeric(row.get("total_pages"), errors="coerce")
            total_pages = int(round(float(raw_total_pages))) if pd.notna(raw_total_pages) else 0
            progress_pct = round((pages_read / total_pages) * 100.0, 2) if total_pages > 0 else 0.0
            current_book = {
                "id": int(row["id"]) if pd.notna(row.get("id")) else None,
                "title": str(row.get("title", "")).strip(),
                "author": str(row.get("author", "")).strip(),
                "pages_read": pages_read,
                "total_pages": total_pages,
                "progress_pct": progress_pct,
            }

    goals_summary = get_yearly_goals_summary(books_df, goals_df)
    year_goal: dict[str, Any] = {
        "year": target_year,
        "completed_books": 0,
        "target_books": None,
        "remaining_books": None,
        "completion_pct": None,
        "goal_met": None,
    }
    if not goals_summary.empty:
        matched = goals_summary[goals_summary["year"] == target_year]
        if not matched.empty:
            g_row = matched.iloc[0]
            target_val = g_row["target_books"]
            rem_val = g_row["remaining_books"]
            pct_val = g_row["completion_pct"]
            met_val = g_row["goal_met"]
            year_goal = {
                "year": target_year,
                "completed_books": int(g_row["completed_books"]),
                "target_books": int(target_val) if pd.notna(target_val) else None,
                "remaining_books": int(rem_val) if pd.notna(rem_val) else None,
                "completion_pct": float(pct_val) if pd.notna(pct_val) else None,
                "goal_met": bool(met_val) if pd.notna(met_val) else None,
            }

    return {
        "top_3_favorites": favorites,
        "total_completed_books": completed_count,
        "currently_reading_book": current_book,
        "reading_speed_pph": calculate_reading_speed(logs_df),
        "top_3_genres": top_3_genres(books_df).to_dict(orient="records"),
        "owned_count": owned_count,
        "completed_count": completed_count,
        "want_to_read_count": want_to_read_count,
        "yearly_goal_progress": year_goal,
    }
