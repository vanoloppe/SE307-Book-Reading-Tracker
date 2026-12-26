"""
visuals.py - Matplotlib visualizations for SE307-51: Book Reading Tracker.

Provides clean, readable profile and reading progress charts built from the
snapshot dictionaries returned by src/stats.py.
"""

from typing import Any
import math
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from matplotlib.patches import FancyBboxPatch, Rectangle

# Cohesive library-inspired color palette
BG_COLOR = "#FAF7F2"
CARD_BG = "#FFFFFF"
CARD_BORDER = "#D8CEBE"
PRIMARY_COLOR = "#2C4A3E"  # Deep forest green
ACCENT_COLOR = "#C28B3B"   # Warm antique gold
TRACK_COLOR = "#EAE3D7"    # Soft parchment track
TEXT_DARK = "#222222"
TEXT_MUTED = "#6B655B"
DIVIDER_COLOR = "#EAE3D7"
FONT_FAMILY = "DejaVu Sans"


def _draw_card_frame(ax: plt.Axes) -> FancyBboxPatch:
    """Draw a rounded library-style card background on the given axes."""
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    card = FancyBboxPatch(
        (0.015, 0.015),
        0.97,
        0.97,
        boxstyle="round,pad=0.0,rounding_size=0.04",
        facecolor=CARD_BG,
        edgecolor=CARD_BORDER,
        linewidth=1.4,
        zorder=1,
    )
    ax.add_patch(card)
    return card


def plot_profile_overview(
    snapshot: dict[str, Any],
    username: str = "Reader",
) -> Figure:
    """
    Render a side-by-side profile overview figure with:
    1) A library-style Reader Card showing username, total completed books,
       owned books count, and current reading speed (pages/hour).
    2) A Circular Progress Tracker (donut chart) showing yearly reading goal
       progress (completed / target books and percentage).

    Returns the Matplotlib Figure object without calling plt.show().
    """
    data = snapshot if isinstance(snapshot, dict) else {}
    clean_name = str(username).strip() if username is not None else ""
    if not clean_name:
        clean_name = "Reader"
    display_name = clean_name if len(clean_name) <= 32 else f"{clean_name[:29]}..."
    name_fontsize = 16.5 if len(display_name) <= 22 else 13.0

    total_completed = int(data.get("total_completed_books") or 0)
    owned_count = int(data.get("owned_count") or 0)
    reading_speed = float(data.get("reading_speed_pph") or 0.0)

    goal = data.get("yearly_goal_progress") or {}
    goal_year = goal.get("year", "")
    goal_completed = int(goal.get("completed_books") or 0)
    raw_target = goal.get("target_books")
    if raw_target is None or (isinstance(raw_target, float) and math.isnan(raw_target)):
        goal_target = None
    else:
        goal_target = int(raw_target)
    has_target = goal_target is not None and goal_target > 0

    if has_target:
        raw_pct = goal.get("completion_pct")
        if raw_pct is None or (isinstance(raw_pct, float) and math.isnan(raw_pct)):
            pct_value = (goal_completed / goal_target) * 100.0
        else:
            pct_value = float(raw_pct)
        goal_met = goal_completed >= goal_target
    else:
        pct_value = None
        goal_met = False

    fig = plt.figure(figsize=(10.5, 4.8), dpi=120, facecolor=BG_COLOR)

    # Left panel: Library-style Reader Card
    ax_card = fig.add_axes([0.04, 0.08, 0.50, 0.84])
    card_patch = _draw_card_frame(ax_card)

    header = Rectangle(
        (0.015, 0.72),
        0.97,
        0.265,
        facecolor=PRIMARY_COLOR,
        edgecolor="none",
        zorder=2,
    )
    ax_card.add_patch(header)
    header.set_clip_path(card_patch)

    # Thin antique gold accent stripe below the header band
    accent_bar = Rectangle(
        (0.015, 0.708),
        0.97,
        0.012,
        facecolor=ACCENT_COLOR,
        edgecolor="none",
        zorder=3,
    )
    ax_card.add_patch(accent_bar)
    accent_bar.set_clip_path(card_patch)

    ax_card.text(
        0.075,
        0.895,
        "LIBRARY READER CARD",
        fontsize=8.5,
        fontweight="bold",
        color="#E5C790",
        family=FONT_FAMILY,
        va="center",
        zorder=4,
    )
    ax_card.text(
        0.075,
        0.795,
        display_name,
        fontsize=name_fontsize,
        fontweight="bold",
        color="#FFFFFF",
        family=FONT_FAMILY,
        va="center",
        zorder=4,
    )

    metrics = [
        ("Completed Books", f"{total_completed}", "all-time", 0.58),
        ("Owned Books", f"{owned_count}", "in collection", 0.40),
        ("Reading Speed", f"{reading_speed:.1f}", "pages / hour", 0.22),
    ]

    for idx, (label, value, unit, y_pos) in enumerate(metrics):
        ax_card.text(
            0.075,
            y_pos,
            label,
            fontsize=11,
            color=TEXT_DARK,
            fontweight="medium",
            family=FONT_FAMILY,
            va="center",
            zorder=4,
        )
        ax_card.text(
            0.925,
            y_pos + 0.02,
            value,
            fontsize=19,
            fontweight="bold",
            color=PRIMARY_COLOR,
            family=FONT_FAMILY,
            ha="right",
            va="center",
            zorder=4,
        )
        ax_card.text(
            0.925,
            y_pos - 0.048,
            unit,
            fontsize=8,
            color=TEXT_MUTED,
            family=FONT_FAMILY,
            ha="right",
            va="center",
            zorder=4,
        )
        if idx < len(metrics) - 1:
            ax_card.plot(
                [0.075, 0.925],
                [y_pos - 0.095, y_pos - 0.095],
                color=DIVIDER_COLOR,
                linewidth=1.0,
                zorder=3,
            )

    current_book = data.get("currently_reading_book")
    if isinstance(current_book, dict) and current_book.get("title"):
        raw_title = str(current_book["title"]).strip()
        short_title = raw_title if len(raw_title) <= 36 else f"{raw_title[:33]}..."
        footer_text = f"Currently Reading: {short_title}"
    else:
        footer_text = "SE307-51  |  Book Reading Tracker"

    ax_card.plot(
        [0.075, 0.925],
        [0.125, 0.125],
        color=DIVIDER_COLOR,
        linewidth=1.0,
        zorder=3,
    )
    ax_card.text(
        0.075,
        0.07,
        footer_text,
        fontsize=8.5,
        color=TEXT_MUTED,
        style="italic",
        family=FONT_FAMILY,
        va="center",
        zorder=4,
    )

    # Right panel: Card frame for Circular Progress Tracker
    ax_goal_card = fig.add_axes([0.57, 0.08, 0.39, 0.84])
    _draw_card_frame(ax_goal_card)

    goal_heading = f"{goal_year} Reading Goal" if goal_year else "Yearly Reading Goal"
    ax_goal_card.text(
        0.5,
        0.895,
        goal_heading,
        fontsize=12.5,
        fontweight="bold",
        color=TEXT_DARK,
        family=FONT_FAMILY,
        ha="center",
        va="center",
        zorder=4,
    )
    ax_goal_card.text(
        0.5,
        0.83,
        "Circular Progress Tracker",
        fontsize=8.5,
        color=TEXT_MUTED,
        family=FONT_FAMILY,
        ha="center",
        va="center",
        zorder=4,
    )

    # Centered donut chart axes inside the right card
    ax_donut = fig.add_axes([0.61, 0.21, 0.31, 0.54])
    ax_donut.set_facecolor("none")

    ring_width = 0.24
    progress_color = ACCENT_COLOR if goal_met else PRIMARY_COLOR

    if has_target:
        filled = min(max(goal_completed, 0), goal_target)
        remaining = max(goal_target - filled, 0)

        if filled == 0:
            sizes = [1.0]
            colors = [TRACK_COLOR]
        elif remaining == 0:
            sizes = [1.0]
            colors = [progress_color]
        else:
            sizes = [filled, remaining]
            colors = [progress_color, TRACK_COLOR]

        ax_donut.pie(
            sizes,
            startangle=90,
            counterclock=False,
            radius=1.0,
            colors=colors,
            wedgeprops={"width": ring_width, "edgecolor": CARD_BG, "linewidth": 1.8},
        )

        pct_label = (
            f"{pct_value:.0f}%" if pct_value.is_integer() else f"{pct_value:.1f}%"
        )
        book_word = "book" if goal_target == 1 else "books"

        ax_donut.text(
            0,
            0.10,
            pct_label,
            fontsize=22,
            fontweight="bold",
            color=progress_color,
            family=FONT_FAMILY,
            ha="center",
            va="center",
        )
        ax_donut.text(
            0,
            -0.21,
            f"{goal_completed} / {goal_target} {book_word}",
            fontsize=9.5,
            color=TEXT_MUTED,
            family=FONT_FAMILY,
            ha="center",
            va="center",
        )

        if goal_met:
            status_text = "Goal reached!"
            status_color = ACCENT_COLOR
            status_weight = "bold"
        else:
            left = goal_target - goal_completed
            left_word = "book" if left == 1 else "books"
            status_text = f"{left} more {left_word} to reach your goal"
            status_color = TEXT_MUTED
            status_weight = "normal"
    else:
        ax_donut.pie(
            [1.0],
            startangle=90,
            counterclock=False,
            radius=1.0,
            colors=[TRACK_COLOR],
            wedgeprops={"width": ring_width, "edgecolor": CARD_BG, "linewidth": 1.8},
        )
        ax_donut.text(
            0,
            0.12,
            f"{goal_completed}",
            fontsize=22,
            fontweight="bold",
            color=PRIMARY_COLOR,
            family=FONT_FAMILY,
            ha="center",
            va="center",
        )
        ax_donut.text(
            0,
            -0.22,
            "completed\n(no target set)",
            fontsize=8.5,
            color=TEXT_MUTED,
            family=FONT_FAMILY,
            ha="center",
            va="center",
        )
        status_text = "No yearly goal configured"
        status_color = TEXT_MUTED
        status_weight = "normal"

    ax_donut.set(xlim=(-1.08, 1.08), ylim=(-1.08, 1.08), aspect="equal")
    ax_donut.axis("off")

    ax_goal_card.text(
        0.5,
        0.09,
        status_text,
        fontsize=9,
        fontweight=status_weight,
        color=status_color,
        family=FONT_FAMILY,
        ha="center",
        va="center",
        zorder=4,
    )

    return fig


from matplotlib.patches import Patch
from matplotlib.ticker import MaxNLocator

try:
    from src.stats import stats_by_author, stats_by_genre
except ImportError:
    from stats import stats_by_author, stats_by_genre


def _style_chart_axes(ax: plt.Axes, grid_axis: str = "x") -> None:
    """Apply clean library-theme styling to a standard Matplotlib chart axes."""
    ax.set_facecolor(CARD_BG)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(CARD_BORDER)
    ax.spines["bottom"].set_color(CARD_BORDER)
    ax.tick_params(colors=TEXT_DARK, labelsize=9.5)
    ax.grid(axis=grid_axis, color=DIVIDER_COLOR, linestyle="--", linewidth=0.9, alpha=0.9)
    ax.set_axisbelow(True)


def plot_genres_chart(books_df: Any) -> Figure:
    """
    Create a horizontal bar chart of completed books per genre, highlighting the top 3.

    Returns the Matplotlib Figure object without calling plt.show().
    """
    df = stats_by_genre(books_df)

    if df.empty:
        fig, ax = plt.subplots(figsize=(8.5, 4.2), dpi=120, facecolor=BG_COLOR)
        ax.set_facecolor(CARD_BG)
        for spine in ax.spines.values():
            spine.set_color(CARD_BORDER)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_title(
            "Completed Books by Genre",
            fontsize=14,
            fontweight="bold",
            color=TEXT_DARK,
            family=FONT_FAMILY,
            pad=14,
        )
        ax.text(
            0.5,
            0.5,
            "No completed books to display yet.",
            ha="center",
            va="center",
            fontsize=11,
            color=TEXT_MUTED,
            style="italic",
            family=FONT_FAMILY,
            transform=ax.transAxes,
        )
        fig.tight_layout()
        return fig

    n_genres = len(df)
    fig_height = max(4.2, 0.52 * n_genres + 1.8)
    fig, ax = plt.subplots(figsize=(9.5, fig_height), dpi=120, facecolor=BG_COLOR)
    _style_chart_axes(ax, grid_axis="x")

    # Reverse order so the highest-ranked genre appears at the top
    df_plot = df.iloc[::-1].reset_index(drop=True)
    ranks = [n_genres - 1 - i for i in range(n_genres)]
    other_color = "#96A89F"
    bar_colors = [ACCENT_COLOR if rank < 3 else other_color for rank in ranks]

    bars = ax.barh(
        df_plot["genre"],
        df_plot["completed_books"],
        color=bar_colors,
        edgecolor="none",
        height=0.62,
        zorder=3,
    )

    max_count = max(int(df_plot["completed_books"].max()), 1)
    ax.set_xlim(0, max_count * 1.42)
    ax.xaxis.set_major_locator(MaxNLocator(integer=True))

    label_offset = max_count * 0.025
    for bar, (_, row) in zip(bars, df_plot.iterrows()):
        count = int(row["completed_books"])
        pages = int(row["total_pages"])
        book_word = "book" if count == 1 else "books"
        ax.text(
            bar.get_width() + label_offset,
            bar.get_y() + bar.get_height() / 2,
            f"{count} {book_word} ({pages:,} pp.)",
            va="center",
            ha="left",
            fontsize=8.8,
            color=TEXT_DARK,
            family=FONT_FAMILY,
        )

    ax.set_xlabel(
        "Completed Books",
        fontsize=10,
        color=TEXT_MUTED,
        family=FONT_FAMILY,
        labelpad=8,
    )
    ax.set_title(
        "Completed Books by Genre",
        fontsize=14,
        fontweight="bold",
        color=TEXT_DARK,
        family=FONT_FAMILY,
        loc="left",
        pad=22,
    )
    ax.text(
        0.0,
        1.02,
        "Top 3 genres highlighted by completed book count",
        transform=ax.transAxes,
        fontsize=9,
        color=TEXT_MUTED,
        family=FONT_FAMILY,
        va="bottom",
    )

    legend_handles = [Patch(facecolor=ACCENT_COLOR, label="Top 3 Genres")]
    if n_genres > 3:
        legend_handles.append(Patch(facecolor=other_color, label="Other Genres"))
    ax.legend(
        handles=legend_handles,
        frameon=True,
        facecolor=CARD_BG,
        edgecolor=CARD_BORDER,
        fontsize=8.8,
        loc="lower right",
    )

    fig.tight_layout()
    return fig


def plot_authors_chart(books_df: Any) -> Figure:
    """
    Create a side-by-side horizontal bar chart of completed books and total pages by author.

    Returns the Matplotlib Figure object without calling plt.show().
    """
    df = stats_by_author(books_df)

    if df.empty:
        fig, ax = plt.subplots(figsize=(9.5, 4.2), dpi=120, facecolor=BG_COLOR)
        ax.set_facecolor(CARD_BG)
        for spine in ax.spines.values():
            spine.set_color(CARD_BORDER)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_title(
            "Completed Books & Pages by Author",
            fontsize=14,
            fontweight="bold",
            color=TEXT_DARK,
            family=FONT_FAMILY,
            pad=14,
        )
        ax.text(
            0.5,
            0.5,
            "No completed books to display yet.",
            ha="center",
            va="center",
            fontsize=11,
            color=TEXT_MUTED,
            style="italic",
            family=FONT_FAMILY,
            transform=ax.transAxes,
        )
        fig.tight_layout()
        return fig

    n_authors = len(df)
    fig_height = max(4.4, 0.50 * n_authors + 1.8)
    fig, (ax_books, ax_pages) = plt.subplots(
        1,
        2,
        figsize=(11.5, fig_height),
        dpi=120,
        sharey=True,
        facecolor=BG_COLOR,
    )

    _style_chart_axes(ax_books, grid_axis="x")
    _style_chart_axes(ax_pages, grid_axis="x")

    y_pos = list(range(n_authors))
    authors = df["author"].tolist()
    counts = df["completed_books"].tolist()
    pages_list = df["total_pages"].tolist()

    bars_books = ax_books.barh(
        y_pos,
        counts,
        color=PRIMARY_COLOR,
        edgecolor="none",
        height=0.62,
        zorder=3,
    )
    bars_pages = ax_pages.barh(
        y_pos,
        pages_list,
        color=ACCENT_COLOR,
        edgecolor="none",
        height=0.62,
        zorder=3,
    )

    ax_books.set_yticks(y_pos)
    ax_books.set_yticklabels(authors, fontsize=9.2, color=TEXT_DARK, family=FONT_FAMILY)
    ax_books.invert_yaxis()

    max_books = max(int(max(counts)), 1)
    max_pages = max(int(max(pages_list)), 1)

    ax_books.set_xlim(0, max_books * 1.28)
    ax_books.xaxis.set_major_locator(MaxNLocator(integer=True))
    ax_pages.set_xlim(0, max_pages * 1.28)

    for bar, count in zip(bars_books, counts):
        ax_books.text(
            bar.get_width() + max_books * 0.03,
            bar.get_y() + bar.get_height() / 2,
            f"{int(count)}",
            va="center",
            ha="left",
            fontsize=8.8,
            color=TEXT_DARK,
            family=FONT_FAMILY,
        )

    for bar, pages in zip(bars_pages, pages_list):
        ax_pages.text(
            bar.get_width() + max_pages * 0.03,
            bar.get_y() + bar.get_height() / 2,
            f"{int(pages):,}",
            va="center",
            ha="left",
            fontsize=8.8,
            color=TEXT_DARK,
            family=FONT_FAMILY,
        )

    ax_books.set_title(
        "Completed Books",
        fontsize=11.5,
        fontweight="bold",
        color=PRIMARY_COLOR,
        family=FONT_FAMILY,
        pad=10,
    )
    ax_books.set_xlabel(
        "Number of Books",
        fontsize=9.5,
        color=TEXT_MUTED,
        family=FONT_FAMILY,
        labelpad=6,
    )

    ax_pages.set_title(
        "Total Pages Read",
        fontsize=11.5,
        fontweight="bold",
        color=ACCENT_COLOR,
        family=FONT_FAMILY,
        pad=10,
    )
    ax_pages.set_xlabel(
        "Total Pages",
        fontsize=9.5,
        color=TEXT_MUTED,
        family=FONT_FAMILY,
        labelpad=6,
    )

    fig.suptitle(
        "Completed Books & Pages by Author",
        fontsize=14,
        fontweight="bold",
        color=TEXT_DARK,
        family=FONT_FAMILY,
        y=0.98,
    )
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    return fig


def _empty_trend_figure(title: str, message: str = "No reading session data to display yet.") -> Figure:
    """Create a styled empty-state Matplotlib figure for trend charts."""
    fig, ax = plt.subplots(figsize=(9.5, 4.4), dpi=120, facecolor=BG_COLOR)
    ax.set_facecolor(CARD_BG)
    for spine in ax.spines.values():
        spine.set_color(CARD_BORDER)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_title(
        title,
        fontsize=14,
        fontweight="bold",
        color=TEXT_DARK,
        family=FONT_FAMILY,
        pad=14,
    )
    ax.text(
        0.5,
        0.5,
        message,
        ha="center",
        va="center",
        fontsize=11,
        color=TEXT_MUTED,
        style="italic",
        family=FONT_FAMILY,
        transform=ax.transAxes,
    )
    fig.tight_layout()
    return fig


def plot_reading_speed_trend(period_df: Any) -> Figure:
    """
    Create a line chart of reading speed (pages/hour) over time from a period summary.

    Returns the Matplotlib Figure object without calling plt.show().
    """
    if (
        period_df is None
        or getattr(period_df, "empty", True)
        or "period" not in period_df.columns
        or "reading_speed_pph" not in period_df.columns
    ):
        return _empty_trend_figure("Reading Speed Over Time")

    df = period_df.copy().sort_values(by="period", ascending=True).reset_index(drop=True)
    periods = df["period"].astype(str).tolist()
    speeds = [float(v) for v in df["reading_speed_pph"].fillna(0)]
    x_idx = list(range(len(periods)))

    fig, ax = plt.subplots(figsize=(9.8, 4.6), dpi=120, facecolor=BG_COLOR)
    _style_chart_axes(ax, grid_axis="y")

    ax.plot(
        x_idx,
        speeds,
        color=PRIMARY_COLOR,
        linewidth=2.4,
        marker="o",
        markersize=6.5,
        markerfacecolor=ACCENT_COLOR,
        markeredgecolor=PRIMARY_COLOR,
        markeredgewidth=1.4,
        zorder=4,
        label="Reading Speed",
    )
    ax.fill_between(x_idx, speeds, 0, color=PRIMARY_COLOR, alpha=0.08, zorder=2)

    avg_speed = sum(speeds) / len(speeds)
    ax.axhline(
        avg_speed,
        color=ACCENT_COLOR,
        linestyle="--",
        linewidth=1.4,
        zorder=3,
        label=f"Average: {avg_speed:.1f} pages/hr",
    )

    max_speed = max(speeds) if speeds else 0.0
    ax.set_ylim(0, max(max_speed * 1.25, 10.0))

    if len(periods) <= 18:
        y_offset = max(max_speed * 0.04, 0.8)
        for x, y in zip(x_idx, speeds):
            ax.text(
                x,
                y + y_offset,
                f"{y:.1f}",
                ha="center",
                va="bottom",
                fontsize=8.3,
                color=TEXT_DARK,
                family=FONT_FAMILY,
                zorder=5,
            )

    ax.set_xticks(x_idx)
    if len(periods) > 6:
        ax.set_xticklabels(periods, rotation=30, ha="right", fontsize=8.8, family=FONT_FAMILY)
    else:
        ax.set_xticklabels(periods, fontsize=9.2, family=FONT_FAMILY)

    ax.set_xlabel("Period", fontsize=10, color=TEXT_MUTED, family=FONT_FAMILY, labelpad=8)
    ax.set_ylabel(
        "Reading Speed (pages / hour)",
        fontsize=10,
        color=TEXT_MUTED,
        family=FONT_FAMILY,
        labelpad=8,
    )
    ax.set_title(
        "Reading Speed Over Time",
        fontsize=14,
        fontweight="bold",
        color=TEXT_DARK,
        family=FONT_FAMILY,
        loc="left",
        pad=14,
    )
    ax.legend(
        frameon=True,
        facecolor=CARD_BG,
        edgecolor=CARD_BORDER,
        fontsize=8.8,
        loc="upper right",
    )

    fig.tight_layout()
    return fig


def plot_pages_read_trend(period_df: Any) -> Figure:
    """
    Create a vertical bar chart of total pages read over time from a period summary.

    Returns the Matplotlib Figure object without calling plt.show().
    """
    if (
        period_df is None
        or getattr(period_df, "empty", True)
        or "period" not in period_df.columns
        or "total_pages" not in period_df.columns
    ):
        return _empty_trend_figure("Total Pages Read Over Time")

    df = period_df.copy().sort_values(by="period", ascending=True).reset_index(drop=True)
    periods = df["period"].astype(str).tolist()
    pages = [int(round(float(v))) for v in df["total_pages"].fillna(0)]
    x_idx = list(range(len(periods)))

    fig, ax = plt.subplots(figsize=(9.8, 4.6), dpi=120, facecolor=BG_COLOR)
    _style_chart_axes(ax, grid_axis="y")

    bars = ax.bar(
        x_idx,
        pages,
        color=ACCENT_COLOR,
        edgecolor="none",
        width=0.58,
        zorder=3,
    )

    max_pages = max(pages) if pages else 0
    ax.set_ylim(0, max(max_pages * 1.22, 10))
    ax.yaxis.set_major_locator(MaxNLocator(integer=True))

    if len(periods) <= 18:
        y_offset = max(max_pages * 0.025, 1.0)
        for bar, val in zip(bars, pages):
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height() + y_offset,
                f"{val:,}",
                ha="center",
                va="bottom",
                fontsize=8.5,
                color=TEXT_DARK,
                family=FONT_FAMILY,
                zorder=4,
            )

    ax.set_xticks(x_idx)
    if len(periods) > 6:
        ax.set_xticklabels(periods, rotation=30, ha="right", fontsize=8.8, family=FONT_FAMILY)
    else:
        ax.set_xticklabels(periods, fontsize=9.2, family=FONT_FAMILY)

    ax.set_xlabel("Period", fontsize=10, color=TEXT_MUTED, family=FONT_FAMILY, labelpad=8)
    ax.set_ylabel(
        "Total Pages Read",
        fontsize=10,
        color=TEXT_MUTED,
        family=FONT_FAMILY,
        labelpad=8,
    )
    ax.set_title(
        "Total Pages Read Over Time",
        fontsize=14,
        fontweight="bold",
        color=TEXT_DARK,
        family=FONT_FAMILY,
        loc="left",
        pad=14,
    )

    fig.tight_layout()
    return fig
