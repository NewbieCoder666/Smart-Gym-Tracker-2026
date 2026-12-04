"""Automated tests for Smart Gym and Fitness Tracker System."""
import contextlib
import io
import os
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch

import smart_gym_fitness_tracker as tracker


class TestWorkoutSession(unittest.TestCase):
    def test_volume_calculation(self):
        item = tracker.WorkoutSession("2026-11-29", "Bench Press", 3, 10, 20)
        self.assertEqual(item.volume_kg, 600)

    def test_calculate_volume_function(self):
        self.assertEqual(tracker.calculate_volume(4, 8, 40), 1280)

    def test_reject_empty_exercise(self):
        with self.assertRaises(ValueError):
            tracker.WorkoutSession("2026-11-29", "  ", 3, 10, 20)

    def test_reject_zero_sets(self):
        with self.assertRaises(ValueError):
            tracker.WorkoutSession("2026-11-29", "Bench Press", 0, 10, 20)

    def test_reject_zero_reps(self):
        with self.assertRaises(ValueError):
            tracker.WorkoutSession("2026-11-29", "Bench Press", 3, 0, 20)

    def test_reject_negative_weight(self):
        with self.assertRaises(ValueError):
            tracker.WorkoutSession("2026-11-29", "Bench Press", 3, 10, -1)

    def test_reject_infinite_weight(self):
        with self.assertRaises(ValueError):
            tracker.WorkoutSession("2026-11-29", "Bench Press", 3, 10, float("inf"))

    def test_reject_invalid_date(self):
        with self.assertRaises(ValueError):
            tracker.WorkoutSession("29-11-2026", "Bench Press", 3, 10, 20)

    def test_bodyweight_entry_has_zero_external_volume(self):
        item = tracker.WorkoutSession("2026-11-29", "Push Ups", 3, 15, 0)
        self.assertEqual(item.volume_kg, 0)


class TestFileHandling(unittest.TestCase):
    def test_csv_append_and_reload(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "logs.csv"
            item = tracker.WorkoutSession("2026-11-29", "Bench Press", 3, 10, 20)
            tracker.append_session(path, item)
            loaded = tracker.load_sessions(path)
            self.assertEqual(len(loaded), 1)
            self.assertEqual(loaded[0].volume_kg, 600)

    def test_missing_file_returns_empty_list(self):
        with tempfile.TemporaryDirectory() as folder:
            self.assertEqual(tracker.load_sessions(Path(folder) / "missing.csv"), [])

    def test_csv_appends_multiple_records(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "logs.csv"
            for exercise in ("Bench Press", "Lat Pulldown"):
                tracker.append_session(path, tracker.WorkoutSession("2026-11-29", exercise, 3, 10, 20))
            self.assertEqual(len(tracker.load_sessions(path)), 2)

    def test_bad_csv_row_is_skipped(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "bad.csv"
            path.write_text("date,exercise,sets,reps,weight_kg,volume_kg\nnot-a-date,Press,x,2,3,6\n", encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(tracker.load_sessions(path), [])


class TestAnalysis(unittest.TestCase):
    def setUp(self):
        self.sessions = [
            tracker.WorkoutSession("2026-11-25", "Bench", 3, 12, 15),
            tracker.WorkoutSession("2026-11-25", "Pulldown", 3, 10, 30),
            tracker.WorkoutSession("2026-11-26", "Squat", 4, 8, 40),
            tracker.WorkoutSession("2026-11-27", "Press", 3, 10, 12),
            tracker.WorkoutSession("2026-11-28", "Deadlift", 3, 6, 60),
            tracker.WorkoutSession("2026-11-29", "Bench", 3, 10, 20),
        ]

    def test_daily_volume_combines_exercises(self):
        result = tracker.daily_volume(self.sessions, "2026-11-25")
        self.assertEqual(result["exercise_count"], 2)
        self.assertEqual(result["total_volume_kg"], 1440)

    def test_daily_volume_empty_day(self):
        result = tracker.daily_volume(self.sessions, "2026-11-30")
        self.assertEqual(result["exercise_count"], 0)
        self.assertEqual(result["total_volume_kg"], 0)

    def test_weekly_summary_counts_distinct_days(self):
        result = tracker.weekly_summary(self.sessions, date(2026, 11, 29))
        self.assertEqual(result["training_days"], 5)
        self.assertEqual(result["exercise_entries"], 6)
        self.assertEqual(result["total_volume_kg"], 4760)

    def test_weekly_summary_excludes_old_records(self):
        old = tracker.WorkoutSession("2026-11-01", "Old session", 1, 1, 10)
        result = tracker.weekly_summary(self.sessions + [old], date(2026, 11, 29))
        self.assertEqual(result["exercise_entries"], 6)

    def test_empty_summary_does_not_divide_by_zero(self):
        result = tracker.weekly_summary([], date(2026, 11, 29))
        self.assertEqual(result["training_days"], 0)
        self.assertEqual(result["average_volume_per_training_day_kg"], 0)

    def test_five_training_days_trigger_recovery_rule(self):
        message, summary = tracker.recovery_recommendation(self.sessions, date(2026, 11, 29))
        self.assertIn("recovery day", message.lower())
        self.assertEqual(summary["training_days"], 5)

    def test_volume_spike_rule(self):
        items = [
            tracker.WorkoutSession("2026-11-25", "A", 1, 10, 10),
            tracker.WorkoutSession("2026-11-26", "B", 1, 10, 10),
            tracker.WorkoutSession("2026-11-27", "C", 3, 10, 20),
        ]
        message, _ = tracker.recovery_recommendation(items, date(2026, 11, 27))
        self.assertIn("25% above", message)

    def test_empty_recommendation(self):
        message, _ = tracker.recovery_recommendation([], date(2026, 11, 29))
        self.assertIn("No workout records", message)


class TestProgramFlow(unittest.TestCase):
    def test_invalid_menu_option_is_handled(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "logs.csv"
            output = io.StringIO()
            with patch("builtins.input", side_effect=["9", "6"]), contextlib.redirect_stdout(output):
                tracker.main(path)
            self.assertIn("Invalid menu choice", output.getvalue())

    def test_add_workout_saves_record(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "logs.csv"
            inputs = ["1", "2026-11-30", "Bench Press", "3", "10", "20", "6"]
            output = io.StringIO()
            with patch("builtins.input", side_effect=inputs), contextlib.redirect_stdout(output):
                tracker.main(path)
            self.assertIn("Workout saved successfully", output.getvalue())
            self.assertEqual(len(tracker.load_sessions(path)), 1)
            self.assertEqual(tracker.load_sessions(path)[0].volume_kg, 600)

    def test_invalid_numeric_input_reprompts(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "logs.csv"
            inputs = ["1", "2026-11-30", "Bench Press", "zero", "3", "10", "20", "6"]
            output = io.StringIO()
            with patch("builtins.input", side_effect=inputs), contextlib.redirect_stdout(output):
                tracker.main(path)
            self.assertIn("Enter a positive whole number", output.getvalue())
            self.assertEqual(len(tracker.load_sessions(path)), 1)

    def test_view_records_displays_sample(self):
        sessions = [tracker.WorkoutSession("2026-11-29", "Bench Press", 3, 10, 20)]
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            tracker.view_records(sessions)
        self.assertIn("Bench Press", output.getvalue())
        self.assertIn("600.00", output.getvalue())


if __name__ == "__main__":
    unittest.main(verbosity=2)
