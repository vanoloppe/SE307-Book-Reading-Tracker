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
