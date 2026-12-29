# SE307-51: Book Reading Tracker

A Python 3 application and interactive Google Colab notebook for tracking personal books, logging reading sessions, monitoring annual reading goals, and visualizing reading statistics.

---

## Student Information

- **Project Code:** SE307-51
- **Project Title:** Book Reading Tracker
- **Course:** SE307
- **Name:** Elif DALMIŞ
- **Student Number:** 230201082
- **GitHub Username:** `vanoloppe`

## Links

- **Google Colab Notebook:** `https://colab.research.google.com/github/vanoloppe/SE307-Book-Reading-Tracker/blob/main/notebooks/project.ipynb#scrollTo=cell-5-charts`
- **5-Minute Presentation Video (Google Drive):** `(https://drive.google.com/file/d/1fH-wOhTWge4sUfSvj52HHXr1TLnRsNha/view?usp=sharing)`

---

## Overview

Book Reading Tracker helps readers organize their personal library, monitor progress on active reads, keep historical reading logs, and evaluate annual reading goals across years. The project provides two interfaces powered by the same modular Python backend (`src/`):

1. **Interactive Google Colab / Jupyter Notebook** (`notebooks/project.ipynb`) designed for one-click **Runtime → Run all** execution with a visual profile dashboard, interactive `ipywidgets` book lists, period summary tables, and Matplotlib charts.
2. **Menu-Driven Command-Line Interface (CLI)** (`src/main.py`) for adding books, logging reading sessions, marking books as completed, filtering lists, and viewing summaries directly in the terminal.

When run for the first time with no CSV files present, `seed_sample_data()` automatically generates realistic sample data across **2024–2026** (14 books, 25 reading sessions, and 3 yearly goals) so every view and chart works out of the box.

---

## Features

- **Profile Overview & Reader Card:** Displays completed books, owned books, overall reading speed (`pages/hour`), currently reading books with page progress bars, pinned favorite books (up to 3), and top 3 genres.
- **Circular Goal Progress Tracker:** Donut chart showing completed vs. target books for the active year, percentage completion, remaining count, and celebratory styling when a goal is met.
- **Library Management & Validation:**
  - Add new books with title, author, genre, total pages, format (`Physical`, `Digital`, etc.), ownership status, and shelf status (`Want to Read`, `Reading`, `Completed`).
  - Log reading sessions with date, pages read, and duration in minutes; automatically updates `pages_read` (capped at `total_pages`), `start_date`, `end_date`, and status transitions.
  - Finish books with an end date, `1–5` rating, short note (max `250` characters), and optional favorite flag (enforcing a maximum of `3` favorites total).
- **Interactive Book Lists & Filtering:** Switch between **Read (Completed)**, **Want to Read**, **Reading**, and **All Books** using `ipywidgets` controls; filter case-insensitively by genre or author (substring matching); view **Status**, **Format**, and **Owned / Not Owned** tags.
- **Period Summaries & Past Years' Goals:** Chronological **Weekly** (`YYYY-Www`), **Monthly** (`YYYY-MM`), and **Yearly** (`YYYY`) tables summarizing total pages, total hours, reading speed, and unique books read, alongside a multi-year goal comparison table.
- **Reading Statistics Charts (Matplotlib):**
  1. Completed Books by Genre (horizontal bar chart highlighting the top 3 genres)
  2. Completed Books & Pages by Author (side-by-side horizontal bar chart)
  3. Reading Speed Over Time (line chart with dashed overall average)
  4. Total Pages Read Over Time (vertical bar chart)

---

## Design Decisions

### 1. CSV Storage Schema (`src/storage.py`)

Data is persisted in plain CSV files inside `data/` using `pandas`, resolved relative to `src/storage.py` so paths remain valid regardless of the working directory:

| File | Columns | Notes |
| --- | --- | --- |
| `data/books.csv` | `id`, `title`, `author`, `genre`, `total_pages`, `pages_read`, `status`, `format`, `owned`, `start_date`, `end_date`, `rating`, `note`, `is_favorite` | Stores the library catalog, ownership/format metadata, ratings (`1–5`), notes (≤ 250 chars), and favorite flags (≤ 3 books). |
| `data/reading_logs.csv` | `log_id`, `date`, `book_id`, `pages_read`, `duration_minutes` | Stores individual reading sessions linked to `books.csv` via `book_id`. |
| `data/goals.csv` | `year`, `target_books` | Stores annual reading targets for current and past years (`2024–2026` in sample data). |

Using CSV keeps the data transparent, easy to inspect/edit outside Python, and straightforward to version or seed automatically in Google Colab without setting up an external database server.

### 2. Reading Speed Formula (`src/stats.py`)

Average reading speed is computed in **pages per hour (`pph`)** from total pages and total minutes across the relevant reading log rows (either overall, per book, or per time period):

$$\text{Reading Speed (pages/hour)} = \frac{\sum \text{pages\_read}}{\left(\sum \text{duration\_minutes}\right) / 60}$$

- Calculated using `total_pages / total_hours` rather than an unweighted average of session speeds so longer sessions properly carry more weight.
- Rounded to 2 decimal places (`round(..., 2)`).
- Safely returns `0.0` when there are no logs or total duration is not positive (preventing division by zero).

### 3. Circular Goal Widget & Visualization Design (`src/visuals.py`)

- `plot_profile_overview()` pairs a **Library Reader Card** with a **Circular Progress Tracker** (Matplotlib pie/donut chart using `wedgeprops={"width": 0.24}`).
- Uses a cohesive library-inspired palette: parchment background (`#FAF7F2`), white cards (`#FFFFFF`), deep forest green (`#2C4A3E`) for active progress, antique gold (`#C28B3B`) when a yearly goal is reached, and muted beige (`#EAE3D7`) for the unfilled track.
- Handles edge cases gracefully: `0` completed books, goals already met/exceeded, and years with no configured target.
- Every plotting function returns a `matplotlib.figure.Figure` object without calling `plt.show()`, keeping rendering cleanly controlled by the caller (`notebooks/project.ipynb`).

---

## Folder Structure

```text
SE307-Book-Reading-Tracker/
├── data/                   # CSV storage directory (auto-seeded on first run)
│   ├── __init__.py
│   ├── books.csv           # Generated by seed_sample_data()
│   ├── reading_logs.csv    # Generated by seed_sample_data()
│   └── goals.csv           # Generated by seed_sample_data()
├── notebooks/              # Google Colab / Jupyter notebook
│   ├── __init__.py
│   └── project.ipynb       # Complete interactive dashboard ("Run all")
├── src/                    # Core Python source modules
│   ├── __init__.py
│   ├── storage.py          # CSV load/save helpers and seed_sample_data()
│   ├── tracker.py          # add_book, log_reading_session, finish_book, filter_books
│   ├── stats.py            # Reading speed, period summaries, goals, profile snapshot
│   ├── visuals.py          # Profile overview and 4 Matplotlib statistics charts
│   └── main.py             # Menu-driven English CLI application
└── README.md               # Project report and usage documentation
```

---

## How to Run

### Option A: Google Colab ("Run all")

1. Open `notebooks/project.ipynb` in Google Colab (using the Colab link above or via **File → Open notebook → GitHub**).
2. Click **Runtime → Run all**.
3. Cell 1 automatically:
   - Installs/imports `pandas`, `matplotlib`, and `ipywidgets`,
   - Clones the repository into `/content/SE307-Book-Reading-Tracker` (if not already present), and
   - Runs `seed_sample_data()` to generate the sample CSV files.
4. Inspect the automatically rendered sections:
   - **Profile View** (Reader Card, Circular Progress Tracker, pinned favorites, counts, currently reading, top 3 genres)
   - **Interactive Book Lists** (buttons/dropdowns to switch shelves and filter by genre or author)
   - **Period Summary & Yearly Goals** (Weekly, Monthly, Yearly tables + multi-year goal table)
   - **Reading Statistics Charts** (all 4 Matplotlib figures)

### Option B: Local CLI

1. **Prerequisites:** Python 3.10+ installed locally.
2. **Clone the repository and navigate into it:**
   ```bash
   git clone https://github.com/vanoloppe/SE307-Book-Reading-Tracker.git
   cd SE307-Book-Reading-Tracker
   ```
3. **Install dependencies:**
   ```bash
   pip install pandas matplotlib ipywidgets
   ```
4. **Run the interactive CLI:**
   ```bash
   python -m src.main
   ```
   *(Alternatively: `python src/main.py`)*
5. Follow the menu options (`0–6`):
   - `1` — View Profile Snapshot
   - `2` — View Read / Want to Read Lists (with genre & author filters)
   - `3` — Add a New Book
   - `4` — Log a Reading Session
   - `5` — Finish a Book (rating, note, favorite flag)
   - `6` — View Reading Statistics & Past Years' Goals
   - `0` — Exit

---

## Contribution Statement

This is an **individual project** completed solely by **Elif DALMIŞ (230201082)** for **SE307**. I designed the project requirements, architecture, CSV data schema, analytics logic, visualization layout, CLI menu flow, and Google Colab notebook structure, reviewed and tested all generated modules, and prepared the final report and presentation.

---

## Libraries & Tools Used

### Python Libraries
- **`pandas`** — CSV persistence (`read_csv`/`to_csv`), DataFrame filtering, datetime period grouping, and summary aggregations.
- **`matplotlib`** — Library-themed Reader Card, circular donut goal tracker, and all 4 reading statistics charts.
- **`ipywidgets`** (with `IPython.display`) — Interactive buttons, dropdown filters, reset button, and live HTML output inside Google Colab / Jupyter.
- **Python Standard Library** — `pathlib`, `datetime`, `typing`, `math`, `html`, `os`, `sys`, `subprocess`.

### AI Tools Statement
- **AI Assistant (Gemini / Antigravity)** was used only as a supporting tool during development—for troubleshooting minor errors, clarifying non-Python setup steps (such as GitHub workflow and Google Colab configuration), refining Markdown documentation, and polishing chart styling.
- The core project design, data structure, Python logic, testing, and final integration were done and verified by the student.
