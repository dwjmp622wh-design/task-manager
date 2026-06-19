#!/usr/bin/env python3
"""
Simple command-line habit tracker.
Data is stored in habits.json in the same directory as this script.
"""

import json
import os
import sys
from datetime import date, timedelta

DATA_FILE = os.path.join(os.path.dirname(__file__), "habits.json")
DATE_FMT = "%Y-%m-%d"


# ── Data helpers ──────────────────────────────────────────────────────────────

def load_data() -> dict:
    """Load habit data from the JSON file, or return an empty structure."""
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE) as f:
            return json.load(f)
    return {"habits": {}}


def save_data(data: dict) -> None:
    """Write habit data back to the JSON file."""
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)


# ── Feature functions ─────────────────────────────────────────────────────────

def add_habit(name: str) -> None:
    """Add a new habit. Each habit stores a list of completion dates."""
    data = load_data()
    if name in data["habits"]:
        print(f'Habit "{name}" already exists.')
        return
    data["habits"][name] = []  # empty list = no completions yet
    save_data(data)
    print(f'Added habit: "{name}"')


def mark_done(name: str) -> None:
    """Mark a habit as completed for today."""
    data = load_data()
    if name not in data["habits"]:
        print(f'Habit "{name}" not found. Add it first with: add "<name>"')
        return

    today = date.today().strftime(DATE_FMT)
    if today in data["habits"][name]:
        print(f'"{name}" is already marked done for today.')
        return

    data["habits"][name].append(today)
    save_data(data)
    print(f'✓ Marked "{name}" as done for {today}')


def streak(dates: list[str]) -> int:
    """
    Calculate the current streak: the number of consecutive days ending
    on today (or yesterday, so a streak isn't broken before you check in).
    """
    if not dates:
        return 0

    done = sorted(set(dates), reverse=True)  # most-recent first, no dupes
    today = date.today()
    streak_count = 0

    # Allow the streak to start from today or yesterday
    cursor = today if done[0] == today.strftime(DATE_FMT) else today - timedelta(days=1)

    for d in done:
        if d == cursor.strftime(DATE_FMT):
            streak_count += 1
            cursor -= timedelta(days=1)
        elif d < cursor.strftime(DATE_FMT):
            break  # gap found — streak is over

    return streak_count


def show_streaks() -> None:
    """Print every habit with its current streak."""
    data = load_data()
    if not data["habits"]:
        print("No habits yet. Add one with: add <name>")
        return

    print("\n── Habits & Streaks ──────────────────────────")
    for name, dates in data["habits"].items():
        s = streak(dates)
        flame = " 🔥" if s >= 3 else ""
        print(f"  {name:<25} streak: {s} day{'s' if s != 1 else ''}{flame}")
    print()


def show_weekly() -> None:
    """
    Print a 7-day grid (oldest → today) with ✓ for done days and · for missed.
    """
    data = load_data()
    if not data["habits"]:
        print("No habits yet. Add one with: add <name>")
        return

    today = date.today()
    days = [today - timedelta(days=i) for i in range(6, -1, -1)]  # Mon … today

    # Header row showing day abbreviations
    header = "  " + " ".join(d.strftime("%a")[:2] for d in days)
    dates_row = "  " + " ".join(d.strftime("%d") for d in days)
    print(f"\n── Weekly View ({'  '.join(d.strftime('%b') for d in [days[0], days[-1]])})")
    print(header)
    print(dates_row)
    print("  " + "─" * (len(days) * 3 - 1))

    for name, dates in data["habits"].items():
        done_set = set(dates)
        marks = []
        for d in days:
            marks.append("✓" if d.strftime(DATE_FMT) in done_set else "·")
        print(f"  {'  '.join(marks)}  {name}")

    print()


# ── CLI entry point ───────────────────────────────────────────────────────────

USAGE = """
Usage:
  python habits.py add "<habit name>"   — add a new habit
  python habits.py done "<habit name>"  — mark a habit done for today
  python habits.py streaks              — show all habits and current streaks
  python habits.py weekly               — show last 7 days for each habit
"""


def main() -> None:
    args = sys.argv[1:]
    if not args:
        print(USAGE)
        return

    command = args[0].lower()

    if command == "add" and len(args) >= 2:
        add_habit(" ".join(args[1:]))
    elif command == "done" and len(args) >= 2:
        mark_done(" ".join(args[1:]))
    elif command == "streaks":
        show_streaks()
    elif command == "weekly":
        show_weekly()
    else:
        print(USAGE)


if __name__ == "__main__":
    main()
