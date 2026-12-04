# Smart Gym & Fitness Tracker System

A menu-driven Python application developed for **Computational Thinking and Programming (2026CSAE100)**. It records workout sessions, calculates training volume, generates daily and seven-day summaries, and displays transparent rule-based recovery prompts.

## Team

| Student | Enrollment number |
|---|---|
| Aayush Kumar | S26CSEU3239 |
| Shubham Singh | S26CSEU3193 |
| HASSAN SHAMSH | S26CSEU3626 |
| Vinit Kumar | S26CSEU3252 |

> Confirm team details and contribution statements with all team members before final submission.

## Features

- Add and validate workout entries.
- Store workout records in CSV format.
- View saved workout records.
- Calculate daily training volume.
- Generate a seven-day activity summary.
- Display transparent rule-based workout/recovery prompts.
- Handle invalid input and malformed CSV rows.
- Run automated tests using Python's built-in `unittest` framework.

## Project structure

```text
Smart-Gym-Fitness-Tracker/
├── smart_gym_fitness_tracker.py
├── workout_logs.csv
├── tests/
│   ├── test_fitness_tracker.py
│   └── test_results.txt
├── docs/
│   ├── report/
│   ├── presentation/
│   └── viva/
├── .github/
│   └── workflows/
│       └── python-tests.yml
├── .gitignore
└── README.md
```

## Requirements

- Python 3.8 or newer.
- No third-party packages are required.

## Run the application

From the repository root:

```bash
python smart_gym_fitness_tracker.py
```

On Windows, you can also use:

```powershell
py smart_gym_fitness_tracker.py
```

The application reads and writes `workout_logs.csv` in the project folder by default. To use another CSV path, set the `FITNESS_TRACKER_DATA` environment variable.

## Run the tests

From the repository root:

```bash
python -m unittest discover -s tests -v
```

The prepared test run completed **25 tests successfully**. GitHub Actions is configured to run the test suite automatically on pushes and pull requests.

## Training-volume formula

`Training volume = sets × repetitions × external weight (kg)`

For example, 3 sets × 10 repetitions × 20 kg = 600 kg.

## Sample data and recommendations

- The included `workout_logs.csv` contains fictional demonstration records dated 25–29 November 2026. They are not real user measurements.
- Recovery prompts use illustrative project thresholds. They are not clinical standards, medical advice, or individualized fitness recommendations.
- A bodyweight exercise can be entered with an external weight of zero.

## Supporting documents

- [Project report (PDF)](docs/report/Python_Project_Report_Milestone2.pdf)
- [Project report (editable DOCX)](docs/report/Python_Project_Report_Milestone2.docx)
- [Presentation (PDF)](docs/presentation/Smart_Gym_Fitness_Tracker_Presentation.pdf)
- [Presentation (editable PPTX)](docs/presentation/Smart_Gym_Fitness_Tracker_Presentation.pptx)
- [Viva preparation guide (PDF)](docs/viva/Viva_Preparation_Guide.pdf)
- [Viva preparation guide (editable DOCX)](docs/viva/Viva_Preparation_Guide.docx)

## Academic integrity and contribution note

Team members should describe only the work they personally completed and verified. Review contribution allocations in the supporting report and update them if they do not accurately reflect the team's work before submission.
