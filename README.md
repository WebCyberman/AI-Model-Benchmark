# AI Model Benchmark

**Language / Langue:** [Français](README.fr.md) | **English**

**Current version: 3.1.2**  
A desktop application built with **Python and PySide6** to compare language models running through **Ollama**.

AI Model Benchmark is a local graphical testing environment. It submits identical questions to two selected models, records their generation performance, and asks each model to assess the other's answer. Results are organized into benchmark runs, stored in SQLite, and exportable as JSON.

> **Important:** AI-generated ratings are subjective. They do not establish factual accuracy. An incorrect answer may still receive a high score.

## Features in v3.1.2

### Dashboard

- Number of tested models and evaluated answers.
- Overall average AI-judge rating and generation speed.
- Model ranking with average score, tokens per second, number of ratings, and average load time.
- Resizable ranking and analysis panels.
- Selectable charts for **generation speed**, **model load time**, and **average AI-judge score**.
- Direct access to the six most recent question results by double-clicking a row.

### Test laboratory

- Configurable Ollama server address (default: `http://localhost:11434`).
- Automatic discovery of locally available models through the Ollama API.
- Selection of two distinct models (A and B).
- Editable test questions, **one question per line**.
- Configurable request timeout and progress reporting.
- Sequential model execution in a Qt background thread (`QThread`) to keep the interface responsive.
- Cooperative stop after the current request completes.

### Cross-evaluation

For each question:

1. Model A generates an answer.
2. Model B generates an answer.
3. Model B evaluates A's answer.
4. Model A evaluates B's answer.
5. The answers, ratings, comments, and performance metrics are saved.

The judge is instructed to return a JSON score from 0 to 10 and a short comment. If the score cannot be parsed, it is recorded as unavailable rather than replaced with an invented value.

### Answer comparison

- Side-by-side model answers and judge comments.
- Ratings, generation speed, total response time, and load time.
- Campaign and question selectors.
- **Previous** and **Next** navigation.
- Automatic selection of the latest result when the comparison view is first opened.
- Direct navigation from the history and dashboard tables.

### Persistent history

- Results stored in `benchmark_v3.sqlite3` across application sessions.
- Campaign and question identifiers.
- Resizable table columns and horizontal scrolling.
- JSON export of the recorded results.
- Confirmation before permanently clearing the SQLite history.

## Requirements

- Windows and Python **3.11** (the development environment used for this project).
- **PySide6** (see `requirements.txt`).
- A running Ollama server with at least two text-generation models.
- Enough system RAM and GPU VRAM for the selected models.

HTTP, JSON, and SQLite operations use the Python standard library. The current charts are rendered with Qt, without an additional plotting dependency.

## Installation

Open the project directory in PyCharm or a terminal.

Create a virtual environment if needed:

```powershell
py -3.11 -m venv .venv
```

Activate it in PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

Check the installed Ollama models:

```powershell
ollama list
```

Launch the desktop application from the directory containing `main.py`:

```powershell
python main.py
```

In PyCharm, select the virtual environment as the project interpreter and run `main.py`.

## Running a benchmark

1. Open **Test Laboratory**.
2. Verify the server address and refresh the model list if necessary.
3. Choose two different models.
4. Enter one question per line.
5. Click **Start** and wait for the cross-evaluations to complete.
6. Explore the **Dashboard**, **History**, and **Comparator**.
7. Use **Export JSON** to save a portable copy of the results.

Each new test run gets a new campaign number. Existing campaigns are retained until explicitly cleared.

## Understanding the metrics

| Metric | Meaning |
| --- | --- |
| AI score /10 | Subjective rating assigned by the opposing model. |
| Tokens/s | Generated output tokens divided by the generation duration reported by Ollama. |
| Total response time (s) | Elapsed time measured by the application for the generation request. |
| Model load time (s) | Model loading duration reported by Ollama. |
| Per-model average | Average over recorded observations involving that model, across campaigns. |

Performance can vary depending on whether models are already loaded, memory availability, and other runtime conditions. Meaningful comparisons should use the same questions and multiple runs.

## Project structure

```text
AI_Model_Benchmark/
├── main.py                 # Qt application entry point and stylesheet loading
├── config.py               # Settings, database path, and version metadata
├── ollama_client.py        # Ollama HTTP API and generation metrics
├── benchmark_worker.py     # Sequential tests and cross-evaluation
├── database.py             # SQLite result repository
├── requirements.txt        # Python dependencies
├── README.md               # Project documentation (language of your choice)
├── README.en.md            # English documentation
├── benchmark_v3.sqlite3    # Local history; generated at runtime (not committed)
└── ui/
    ├── __init__.py
    ├── common.py           # Shared table helpers
    ├── main_window.py      # Navigation and application coordination
    ├── dashboard_page.py   # Metrics, ranking, and analysis panels
    ├── speed_chart.py      # Reusable native Qt chart
    ├── laboratory_page.py  # Test setup and progress
    ├── comparison_page.py  # Side-by-side answers and navigation
    ├── history_page.py     # Detailed result history
    └── theme.qss           # Visual theme
```

### Data flow

```text
Test Laboratory
    |
    v
BenchmarkWorker (QThread)
    |
    v
OllamaClient -> Ollama API
    |
    v
Answers + performance metrics + cross-evaluations
    |
    v
ResultRepository -> benchmark_v3.sqlite3
    |
    v
Dashboard / History / Comparator / JSON export
```

Network calls and judge evaluations run in the worker thread. UI components receive results through Qt signals.

## Centralized version information

Application metadata is maintained in `config.py`, for example:

```python
APP_NAME = "AI Model Benchmark"
APP_VERSION = "3.1.2"
APP_BACKEND = "Ollama"
```

The window title and version label are derived from these settings. For a new release, update `APP_VERSION` and the changelog below. Markdown files are **not** updated automatically when the Python version changes.

## Data safety and backups

- Close the application before copying or moving the SQLite database.
- Back up `benchmark_v3.sqlite3` before upgrades or destructive operations.
- Keep the database in the location configured by `config.py` (currently beside `main.py`).
- A local `old/` folder may hold previous code versions, but is not a substitute for a database backup.
- JSON export is available; the current GUI does not provide JSON import.
- **Clear Results** deletes SQLite records after confirmation; it does not merely hide table rows.
- Do not commit local benchmark databases, credentials, private model responses, or other personal data to a public repository.

## Known limitations

- Cross-evaluation scores may be biased or inconsistent.
- Mathematical and factual answers are not yet checked against independent reference answers.
- Generated Python code is not automatically executed in a secure test sandbox.
- Direct GPU/VRAM usage monitoring is not implemented.
- No automated cold/warm repetitions or advanced statistical analysis yet.
- Charts show averages without confidence intervals.
- Each nonempty line is treated as a separate question; multiline prompts require a different input format.

## Version history

| Version | Main changes |
| --- | --- |
| 3.0 | Initial graphical application with SQLite history. |
| 3.0.1 | Modular Python project structure. |
| 3.1 | Dashboard ranking, generation-speed chart, and recent results. |
| 3.1.1 | Standalone comparator with campaign/question selection and previous/next navigation. |
| **3.1.2** | Resizable dashboard panels, selectable speed/load/score charts, and centralized version metadata. |

## Roadmap (not yet implemented)

- Objective verification of calculations and instruction compliance.
- Secure, isolated testing of generated code.
- Automated repeated runs and stability measurements.
- Filters by model, campaign, and test category.
- Historical trend charts, statistical summaries, and report generation.
- Optional GPU memory and resource monitoring.

## Project status

**Experimental project under active development.** Features described above reflect version 3.1.2. Roadmap items are not yet available.
