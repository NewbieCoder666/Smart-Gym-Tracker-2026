"""Smart Gym and Fitness Tracker System
Course : Computational Thinking and Programming (2026CSAE100)
Project : Milestone 2 - Final Implementation

A beginner-friendly console application for recording workout sessions,
calculating training volume, reviewing a seven-day activity summary and
showing transparent rule-based recovery prompts.

Data model: WorkoutSession objects stored in a Python list.
CSV columns: date, exercise, sets, reps, weight_kg, volume_kg
Training volume = sets x repetitions x external weight (kg).

The included records are demonstration data only. The recovery prompt is an
educational rule, not medical advice or individualized fitness guidance.
"""

import csv
import math
import os
from datetime import date, datetime, timedelta
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = Path(os.environ.get("FITNESS_TRACKER_DATA", BASE_DIR / "workout_logs.csv"))
FIELDS = ["date", "exercise", "sets", "reps", "weight_kg", "volume_kg"]
LINE = "=" * 62


class WorkoutSession:
    """One workout exercise entry, with validated attributes and behaviour."""

    def __init__(self, workout_date, exercise, sets, reps, weight_kg):
        try:
            self.workout_date = date.fromisoformat(str(workout_date)).isoformat()
        except ValueError as error:
            raise ValueError("Date must use YYYY-MM-DD format.") from error

        self.exercise = str(exercise).strip()
        if not self.exercise:
            raise ValueError("Exercise name cannot be empty.")

        if isinstance(sets, bool) or int(sets) <= 0:
            raise ValueError("Sets must be a positive whole number.")
        if isinstance(reps, bool) or int(reps) <= 0:
            raise ValueError("Repetitions must be a positive whole number.")

        weight = float(weight_kg)
        if not math.isfinite(weight) or weight < 0:
            raise ValueError("Weight must be a finite number greater than or equal to zero.")

        self.sets = int(sets)
        self.reps = int(reps)
        self.weight_kg = weight

    @property
    def volume_kg(self):
        """Return external-load training volume for this exercise entry."""
        return self.sets * self.reps * self.weight_kg

    def to_dict(self):
        """Convert the object to a dictionary suitable for CSV writing."""
        return {
            "date": self.workout_date,
            "exercise": self.exercise,
            "sets": self.sets,
            "reps": self.reps,
            "weight_kg": f"{self.weight_kg:.2f}",
            "volume_kg": f"{self.volume_kg:.2f}",
        }

    @classmethod
    def from_dict(cls, row):
        """Create a validated workout object from one CSV row."""
        return cls(row["date"], row["exercise"], int(row["sets"]),
                   int(row["reps"]), float(row["weight_kg"]))


def calculate_volume(sets, reps, weight_kg):
    """Calculate training volume using sets x reps x external weight."""
    if int(sets) <= 0 or int(reps) <= 0 or float(weight_kg) < 0:
        raise ValueError("Sets and reps must be positive; weight cannot be negative.")
    return int(sets) * int(reps) * float(weight_kg)


def parse_date(text):
    """Validate and normalize a YYYY-MM-DD date string."""
    return date.fromisoformat(text.strip()).isoformat()


def read_date(prompt, default_today=True):
    """Read a valid date; Enter selects today's date when allowed."""
    while True:
        raw = input(prompt).strip()
        if not raw and default_today:
            return date.today().isoformat()
        try:
            return parse_date(raw)
        except ValueError:
            print("Invalid date. Use YYYY-MM-DD (for example, 2026-11-30).")


def read_non_empty(prompt):
    """Read a non-empty text value."""
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("Input cannot be blank. Please try again.")


def read_positive_int(prompt):
    """Read an integer greater than zero, re-prompting on invalid input."""
    while True:
        raw = input(prompt).strip()
        try:
            value = int(raw)
            if value <= 0:
                raise ValueError
            return value
        except ValueError:
            print("Enter a positive whole number, such as 3.")


def read_non_negative_float(prompt):
    """Read a finite number greater than or equal to zero."""
    while True:
        raw = input(prompt).strip()
        try:
            value = float(raw)
            if not math.isfinite(value) or value < 0:
                raise ValueError
            return value
        except ValueError:
            print("Enter a valid number greater than or equal to zero.")


def load_sessions(file_path=DATA_FILE):
    """Load valid workout records from CSV; return an empty list if absent."""
    path = Path(file_path)
    if not path.exists() or path.stat().st_size == 0:
        return []

    sessions = []
    with path.open("r", newline="", encoding="utf-8") as csv_file:
        reader = csv.DictReader(csv_file)
        for line_number, row in enumerate(reader, start=2):
            try:
                sessions.append(WorkoutSession.from_dict(row))
            except (KeyError, TypeError, ValueError):
                print(f"Warning: skipped invalid CSV row {line_number}.")
    return sessions


def append_session(file_path, session):
    """Append a validated workout to CSV, creating its header if required."""
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    write_header = not path.exists() or path.stat().st_size == 0
    with path.open("a", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=FIELDS)
        if write_header:
            writer.writeheader()
        writer.writerow(session.to_dict())


def daily_volume(sessions, target_date):
    """Return all exercises and the total volume for one selected day."""
    matching = [s for s in sessions if s.workout_date == target_date]
    return {
        "date": target_date,
        "exercise_count": len(matching),
        "total_volume_kg": sum(s.volume_kg for s in matching),
        "sessions": matching,
    }


def weekly_summary(sessions, reference_date=None):
    """Summarize the seven calendar days ending on reference_date, inclusive."""
    reference_date = reference_date or date.today()
    start_date = reference_date - timedelta(days=6)
    recent = [s for s in sessions
              if start_date <= date.fromisoformat(s.workout_date) <= reference_date]

    daily_totals = {}
    for session in recent:
        daily_totals[session.workout_date] = (
            daily_totals.get(session.workout_date, 0.0) + session.volume_kg
        )

    total = sum(daily_totals.values())
    training_days = len(daily_totals)
    return {
        "start_date": start_date.isoformat(),
        "end_date": reference_date.isoformat(),
        "training_days": training_days,
        "exercise_entries": len(recent),
        "total_volume_kg": total,
        "average_volume_per_training_day_kg": total / training_days if training_days else 0.0,
        "daily_volumes": dict(sorted(daily_totals.items())),
    }


def recovery_recommendation(sessions, reference_date=None):
    """Apply simple, transparent training-frequency and volume-spike rules.

    The output is an educational project suggestion. It does not evaluate
    injuries, sleep, health conditions, individual capacity or medical risk.
    """
    summary = weekly_summary(sessions, reference_date)
    if not sessions:
        return "No workout records are available. Add a few sessions before reviewing a trend.", summary

    if summary["training_days"] >= 5:
        return ("A recovery day may be useful: 5 or more distinct training days "
                "were logged in the last 7 days."), summary

    daily = summary["daily_volumes"]
    if not daily:
        return "No training was logged in the selected 7-day window. Add recent records to review a pattern.", summary

    latest_day = max(daily)
    latest_volume = daily[latest_day]
    earlier_volumes = [volume for day, volume in daily.items() if day != latest_day]
    if earlier_volumes:
        earlier_average = sum(earlier_volumes) / len(earlier_volumes)
        if earlier_average > 0 and latest_volume > 1.25 * earlier_average:
            return ("The latest logged day's volume is more than 25% above the earlier "
                    "active-day average. Consider keeping the next session lighter "
                    "and reviewing how you feel."), summary

    return ("The recorded pattern does not trigger the project's recovery rules. "
            "Maintain a consistent routine and increase training gradually."), summary


def add_workout(sessions, file_path=DATA_FILE):
    """Collect, validate, calculate and store one workout entry."""
    print("\n--- Add Workout Session ---")
    workout_date = read_date(f"Date [Enter for today, {date.today().isoformat()}]: ")
    exercise = read_non_empty("Exercise name: ")
    sets = read_positive_int("Number of sets: ")
    reps = read_positive_int("Repetitions per set: ")
    weight = read_non_negative_float("Weight in kg (enter 0 for no external load): ")

    try:
        session = WorkoutSession(workout_date, exercise, sets, reps, weight)
        append_session(file_path, session)
        sessions.append(session)
        print("\nWorkout saved successfully.")
        print(f"Training volume: {sets} x {reps} x {weight:g} = {session.volume_kg:.2f} kg")
    except (ValueError, OSError) as error:
        print(f"Could not save this workout: {error}")


def view_records(sessions):
    """Display stored workout records in date order."""
    print("\n--- Workout Records ---")
    if not sessions:
        print("No workout records found. Add a workout to begin.")
        return

    print(f"{'Date':<12} {'Exercise':<22} {'Sets':>4} {'Reps':>5} {'Weight':>10} {'Volume':>11}")
    print("-" * 70)
    for item in sorted(sessions, key=lambda s: (s.workout_date, s.exercise)):
        print(f"{item.workout_date:<12} {item.exercise[:22]:<22} {item.sets:>4} "
              f"{item.reps:>5} {item.weight_kg:>10.2f} {item.volume_kg:>11.2f}")
    print(f"\nTotal exercise entries: {len(sessions)}")


def show_daily_volume(sessions):
    """Ask for a date and print each exercise and the daily total."""
    print("\n--- Calculate Daily Training Volume ---")
    target = read_date(f"Date [Enter for today, {date.today().isoformat()}]: ")
    result = daily_volume(sessions, target)
    if result["exercise_count"] == 0:
        print(f"No workout records found for {target}.")
        return

    for item in result["sessions"]:
        print(f"{item.exercise}: {item.sets} x {item.reps} x {item.weight_kg:g} = {item.volume_kg:.2f} kg")
    print(f"Total training volume for {target}: {result['total_volume_kg']:.2f} kg")


def show_weekly_summary(sessions):
    """Display seven-day training frequency and volume totals."""
    print("\n--- Seven-Day Training Summary ---")
    result = weekly_summary(sessions)
    print(f"Period: {result['start_date']} to {result['end_date']}")
    print(f"Training days: {result['training_days']} / 7")
    print(f"Exercise entries: {result['exercise_entries']}")
    print(f"Total volume: {result['total_volume_kg']:.2f} kg")
    print(f"Average per training day: {result['average_volume_per_training_day_kg']:.2f} kg")
    if result["daily_volumes"]:
        print("Daily volumes:")
        for day, volume in result["daily_volumes"].items():
            print(f"  {day}: {volume:.2f} kg")


def show_recommendation(sessions):
    """Display a rule-based recovery suggestion and its data summary."""
    print("\n--- Workout / Recovery Recommendation ---")
    message, summary = recovery_recommendation(sessions)
    print(f"Training days in last 7 days: {summary['training_days']}")
    print(f"Total volume in last 7 days: {summary['total_volume_kg']:.2f} kg")
    print("Project rule-based suggestion:")
    print(message)
    print("Note: This is an educational rule, not medical or individualized fitness advice.")


def main(data_file=DATA_FILE):
    """Run the menu loop until the user chooses Exit."""
    sessions = load_sessions(data_file)
    print(LINE)
    print("             SMART GYM & FITNESS TRACKER")
    print("              Track your training progress")
    print(LINE)
    print(f"Loaded {len(sessions)} workout record(s).")

    while True:
        print("\nMAIN MENU")
        print("1. Add workout session")
        print("2. View workout records")
        print("3. Calculate daily training volume")
        print("4. View seven-day training summary")
        print("5. Get workout / recovery recommendation")
        print("6. Exit")
        choice = input("Enter your choice (1-6): ").strip()

        if choice == "1":
            add_workout(sessions, data_file)
        elif choice == "2":
            view_records(sessions)
        elif choice == "3":
            show_daily_volume(sessions)
        elif choice == "4":
            show_weekly_summary(sessions)
        elif choice == "5":
            show_recommendation(sessions)
        elif choice == "6":
            print("\nThank you for using Smart Gym & Fitness Tracker. Goodbye!")
            break
        else:
            print("Invalid menu choice. Please select a number from 1 to 6.")


if __name__ == "__main__":
    main()
