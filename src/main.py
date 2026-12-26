"""
main.py - Menu-driven English CLI app for SE307-51: Book Reading Tracker.

Uses src/storage.py, src/tracker.py, and src/stats.py without modifying them.
"""

from datetime import date
import pandas as pd

try:
    from src.storage import (
        load_books,
        load_goals,
        load_logs,
        seed_sample_data,
    )
    from src.tracker import (
        add_book,
        filter_books,
        finish_book,
        log_reading_session,
    )
    from src.stats import (
        calculate_reading_speed,
        get_period_summary,
        get_profile_snapshot,
        get_yearly_goals_summary,
        stats_by_author,
        stats_by_genre,
    )
except ImportError:
    from storage import (
        load_books,
        load_goals,
        load_logs,
        seed_sample_data,
    )
    from tracker import (
        add_book,
        filter_books,
        finish_book,
        log_reading_session,
    )
    from stats import (
        calculate_reading_speed,
        get_period_summary,
        get_profile_snapshot,
        get_yearly_goals_summary,
        stats_by_author,
        stats_by_genre,
    )


def prompt_non_empty(message: str) -> str:
    """Prompt until a non-empty string is entered."""
    while True:
        value = input(message).strip()
        if value:
            return value
        print("Input cannot be empty. Please try again.")


def prompt_positive_int(message: str) -> int:
    """Prompt until a positive integer is entered."""
    while True:
        raw = input(message).strip()
        try:
            value = int(raw)
        except ValueError:
            print("Please enter a valid whole number.")
            continue
        if value <= 0:
            print("Please enter a number greater than 0.")
            continue
        return value


def prompt_int_in_range(message: str, min_val: int, max_val: int) -> int:
    """Prompt until an integer within [min_val, max_val] is entered."""
    while True:
        raw = input(message).strip()
        try:
            value = int(raw)
        except ValueError:
            print("Please enter a valid whole number.")
            continue
        if not (min_val <= value <= max_val):
            print(f"Please enter a number between {min_val} and {max_val}.")
            continue
        return value


def prompt_yes_no(message: str) -> bool:
    """Prompt until the user enters y/yes or n/no."""
    while True:
        raw = input(message).strip().lower()
        if raw in {"y", "yes"}:
            return True
        if raw in {"n", "no"}:
            return False
        print("Please enter 'y' for yes or 'n' for no.")


def prompt_date(message: str, default: str | None = None) -> str:
    """Prompt for a valid YYYY-MM-DD date string, with an optional default."""
    while True:
        raw = input(message).strip()
        if not raw and default is not None:
            return default
        try:
            date.fromisoformat(raw)
            return raw
        except ValueError:
            print("Invalid date format. Please use YYYY-MM-DD (e.g., 2026-04-15).")


def prompt_status() -> str:
    """Prompt for a book status, defaulting to 'Want to Read'."""
    options = {
        "": "Want to Read",
        "1": "Want to Read",
        "2": "Reading",
        "3": "Completed",
    }
    print("Status: [1] Want to Read (default), [2] Reading, [3] Completed")
    while True:
        choice = input("Select status (Enter for default): ").strip()
        if choice in options:
            return options[choice]
        print("Invalid choice. Please enter 1, 2, 3, or press Enter.")


def print_books_table(df: pd.DataFrame) -> None:
    """Display a concise list of books from a DataFrame."""
    if df.empty:
        print("No books found.")
        return

    for _, row in df.iterrows():
        book_id = int(row["id"]) if pd.notna(row.get("id")) else "?"
        title = str(row.get("title", "")).strip()
        author = str(row.get("author", "")).strip()
        genre = str(row.get("genre", "")).strip()
        pages_read = int(row["pages_read"]) if pd.notna(row.get("pages_read")) else 0
        total_pages = int(row["total_pages"]) if pd.notna(row.get("total_pages")) else 0
        status = str(row.get("status", "")).strip()
        fmt = str(row.get("format", "")).strip()
        owned = "Owned" if bool(row.get("owned", False)) else "Not Owned"
        fav_mark = " *" if pd.notna(row.get("is_favorite")) and bool(row.get("is_favorite")) else ""
        rating = row.get("rating")
        rating_str = f" | Rating: {int(rating)}/5" if pd.notna(rating) else ""
        note = row.get("note")
        note_str = f" | Note: {str(note).strip()}" if pd.notna(note) and str(note).strip() else ""

        print(
            f"  [{book_id}] {title}{fav_mark} by {author} ({genre}) | "
            f"{pages_read}/{total_pages} pp | {status} | {fmt} | {owned}"
            f"{rating_str}{note_str}"
        )


def view_profile_snapshot() -> None:
    """Option 1: Display the user's reading profile snapshot."""
    books_df = load_books()
    logs_df = load_logs()
    goals_df = load_goals()
    current_year = date.today().year

    snapshot = get_profile_snapshot(books_df, logs_df, goals_df, year=current_year)

    print(f"\n=== Profile Snapshot ({current_year}) ===")
    print(f"Total Completed Books : {snapshot['total_completed_books']}")
    print(f"Want to Read          : {snapshot['want_to_read_count']}")
    print(f"Owned Books           : {snapshot['owned_count']}")
    print(f"Reading Speed         : {snapshot['reading_speed_pph']:.2f} pages/hour")

    print("\nCurrently Reading:")
    current = snapshot["currently_reading_book"]
    if current:
        print(
            f"  [{current['id']}] {current['title']} by {current['author']} "
            f"({current['pages_read']}/{current['total_pages']} pp, {current['progress_pct']}%)"
        )
    else:
        print("  None")

    print("\nFavorite Books (Top 3):")
    favorites = snapshot["top_3_favorites"]
    if favorites:
        for fav in favorites:
            rating = f"{fav['rating']}/5" if fav["rating"] is not None else "Unrated"
            print(f"  - {fav['title']} by {fav['author']} ({fav['genre']}, {rating})")
    else:
        print("  None yet")

    print("\nTop 3 Genres:")
    top_genres = snapshot["top_3_genres"]
    if top_genres:
        for item in top_genres:
            print(
                f"  - {item['genre']}: {item['completed_books']} book(s), "
                f"{item['total_pages']} pages"
            )
    else:
        print("  No completed books yet")

    print(f"\n{current_year} Reading Goal:")
    goal = snapshot["yearly_goal_progress"]
    if goal["target_books"] is None:
        print(f"  Completed: {goal['completed_books']} (no target set for {current_year})")
    else:
        status_label = "Met" if goal["goal_met"] else f"{goal['remaining_books']} remaining"
        print(
            f"  {goal['completed_books']}/{goal['target_books']} books "
            f"({goal['completion_pct']}%) - {status_label}"
        )


def view_book_lists() -> None:
    """Option 2: View Read / Want to Read lists with optional genre and author filters."""
    print("\n=== View Book Lists ===")
    print("1. Read (Completed)")
    print("2. Want to Read")
    print("3. Currently Reading")
    print("0. Back")

    choice = input("Select a list: ").strip()
    status_map = {
        "1": "Completed",
        "2": "Want to Read",
        "3": "Reading",
    }
    if choice == "0":
        return
    if choice not in status_map:
        print("Invalid selection. Returning to main menu.")
        return

    status = status_map[choice]
    genre = input("Filter by genre (press Enter to skip): ").strip() or None
    author = input("Filter by author (press Enter to skip): ").strip() or None

    books_df = load_books()
    filtered = filter_books(books_df, status=status, genre=genre, author=author)

    print(f"\n--- {status} ({len(filtered)} book(s)) ---")
    print_books_table(filtered)


def handle_add_book() -> None:
    """Option 3: Add a new book manually."""
    print("\n=== Add a New Book ===")
    title = prompt_non_empty("Title: ")
    author = prompt_non_empty("Author: ")
    genre = prompt_non_empty("Genre: ")
    total_pages = prompt_positive_int("Total pages: ")
    book_format = prompt_non_empty("Format (e.g., Physical, Digital, Audiobook): ")
    owned = prompt_yes_no("Do you own this book? (y/n): ")
    status = prompt_status()

    try:
        created = add_book(
            title=title,
            author=author,
            genre=genre,
            total_pages=total_pages,
            book_format=book_format,
            owned=owned,
            status=status,
        )
        print(f"Added book [{created['id']}] '{created['title']}' by {created['author']}.")
    except ValueError as exc:
        print(f"Could not add book: {exc}")


def handle_log_session() -> None:
    """Option 4: Log a reading session."""
    books_df = load_books()
    if books_df.empty:
        print("\nNo books available. Add a book first.")
        return

    print("\n=== Log a Reading Session ===")
    print_books_table(books_df)
    print()

    book_id = prompt_positive_int("Book ID: ")
    today_str = date.today().isoformat()
    session_date = prompt_date(f"Date YYYY-MM-DD (Enter for {today_str}): ", default=today_str)
    pages_read = prompt_positive_int("Pages read: ")
    duration_minutes = prompt_positive_int("Duration (minutes): ")

    try:
        log = log_reading_session(
            book_id=book_id,
            date=session_date,
            pages_read=pages_read,
            duration_minutes=duration_minutes,
        )
        print(
            f"Logged session #{log['log_id']}: {log['pages_read']} pages "
            f"in {log['duration_minutes']} min on {log['date']}."
        )
    except ValueError as exc:
        print(f"Could not log session: {exc}")


def handle_finish_book() -> None:
    """Option 5: Mark a book as finished with rating, note, and favorite flag."""
    books_df = load_books()
    if books_df.empty:
        print("\nNo books available. Add a book first.")
        return

    print("\n=== Finish a Book ===")
    print_books_table(books_df)
    print()

    book_id = prompt_positive_int("Book ID: ")
    today_str = date.today().isoformat()
    end_date = prompt_date(f"End date YYYY-MM-DD (Enter for {today_str}): ", default=today_str)
    rating = prompt_int_in_range("Rating (1-5): ", 1, 5)

    while True:
        note = input("Short note (max 250 chars, Enter to skip): ").strip()
        if len(note) <= 250:
            break
        print(f"Note is {len(note)} characters long. Maximum allowed is 250.")

    is_favorite = prompt_yes_no("Mark as favorite? (max 3 total) (y/n): ")

    try:
        updated = finish_book(
            book_id=book_id,
            end_date=end_date,
            rating=rating,
            note=note,
            is_favorite=is_favorite,
        )
        print(f"Finished '{updated['title']}' with rating {rating}/5.")
    except ValueError as exc:
        print(f"Could not finish book: {exc}")


def view_statistics() -> None:
    """Option 6: View reading statistics and past years' goals."""
    books_df = load_books()
    logs_df = load_logs()
    goals_df = load_goals()

    print("\n=== Reading Statistics & Yearly Goals ===")
    speed = calculate_reading_speed(logs_df)
    print(f"Overall Reading Speed: {speed:.2f} pages/hour")

    print("\n--- Yearly Reading Goals ---")
    yearly = get_yearly_goals_summary(books_df, goals_df)
    if yearly.empty:
        print("No goals or completed books found.")
    else:
        for _, row in yearly.iterrows():
            year = int(row["year"])
            completed = int(row["completed_books"])
            target = row["target_books"]
            if pd.isna(target):
                print(f"  {year}: {completed} completed (no target set)")
            else:
                pct = float(row["completion_pct"])
                met = "Goal Met" if bool(row["goal_met"]) else f"{int(row['remaining_books'])} remaining"
                print(f"  {year}: {completed}/{int(target)} books ({pct}%) - {met}")

    print("\n--- Period Summary ---")
    period_input = input("Choose period - [1] Weekly, [2] Monthly (default), [3] Yearly: ").strip()
    period_map = {"": "monthly", "1": "weekly", "2": "monthly", "3": "yearly"}
    if period_input not in period_map:
        print("Invalid choice. Defaulting to monthly.")
        period = "monthly"
    else:
        period = period_map[period_input]

    summary = get_period_summary(logs_df, books_df, period=period)
    if summary.empty:
        print("No reading session logs found.")
    else:
        print(f"\nSummary ({period.capitalize()}):")
        for _, row in summary.iterrows():
            books_list = ", ".join(row["books_read"])
            print(
                f"  {row['period']}: {int(row['total_pages'])} pp | "
                f"{float(row['total_duration_hours']):.2f} h | "
                f"{float(row['reading_speed_pph']):.2f} pp/h | "
                f"Books: {books_list}"
            )

    print("\n--- Completed Books by Genre ---")
    genre_df = stats_by_genre(books_df)
    if genre_df.empty:
        print("No completed books yet.")
    else:
        for _, row in genre_df.iterrows():
            print(
                f"  {row['genre']}: {int(row['completed_books'])} book(s), "
                f"{int(row['total_pages'])} pages"
            )

    print("\n--- Completed Books by Author ---")
    author_df = stats_by_author(books_df)
    if author_df.empty:
        print("No completed books yet.")
    else:
        for _, row in author_df.iterrows():
            print(
                f"  {row['author']}: {int(row['completed_books'])} book(s), "
                f"{int(row['total_pages'])} pages"
            )


def show_menu() -> None:
    """Print the main CLI menu."""
    print("\n===============================")
    print("   SE307-51 Book Reading Tracker")
    print("===============================")
    print("1. View Profile Snapshot")
    print("2. View Read / Want to Read Lists")
    print("3. Add a New Book")
    print("4. Log a Reading Session")
    print("5. Finish a Book")
    print("6. View Reading Statistics & Past Years' Goals")
    print("0. Exit")


def main() -> None:
    """Run the interactive CLI loop."""
    seed_sample_data()

    actions = {
        "1": view_profile_snapshot,
        "2": view_book_lists,
        "3": handle_add_book,
        "4": handle_log_session,
        "5": handle_finish_book,
        "6": view_statistics,
    }

    while True:
        show_menu()
        try:
            choice = input("Choose an option: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if choice == "0":
            print("Goodbye!")
            break

        action = actions.get(choice)
        if action is None:
            print("Invalid option. Please enter a number from 0 to 6.")
            continue

        try:
            action()
        except (EOFError, KeyboardInterrupt):
            print("\nAction cancelled.")


if __name__ == "__main__":
    main()
