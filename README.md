# LeetCode Integrity Analyzer

A minimal black coder-themed web app that analyzes a LeetCode profile in real time using LeetCode's GraphQL API.

The app focuses on practical profile signals instead of only solved counts. It highlights:

- overall solved distribution
- recent accepted submissions
- suspicious solving patterns
- readiness score
- topic strengths and weak areas
- a simple mock interview helper

## Tech Stack

- Backend: Python, Flask
- Frontend: HTML, CSS, JavaScript
- Data source: LeetCode GraphQL API
- Charts: Plotly.js

## Project Structure

```text
leetcode checker/
├── README.md
├── requirements.txt
├── run.ps1
├── server.py
├── pydeps/
├── templates/
│   └── index.html
└── static/
    ├── css/
    │   └── styles.css
    └── js/
        └── app.js
```

## What Each File Does

- `server.py`
  Flask server and API logic. Fetches live profile data from LeetCode, computes integrity heuristics, readiness score, topic summaries, and prep suggestions.

- `templates/index.html`
  Main UI layout for the website.

- `static/css/styles.css`
  Minimal black coder-style UI styling.

- `static/js/app.js`
  Frontend logic for input handling, API calls, rendering dashboard data, and mock interview mode.

- `run.ps1`
  PowerShell launcher script for this workspace.

- `requirements.txt`
  Python dependencies used by the app.

- `pydeps/`
  Local dependency folder used in this workspace because Python/Flask was not available normally on PATH.

## Languages Used

- Python
- HTML
- CSS
- JavaScript

## Features

- Real-time LeetCode profile analysis
- Accepts username or full profile URL
- Solved count breakdown: total, easy, medium, hard
- Integrity monitor with suspicious flags
- Job readiness gauge
- Strength and weakness topic summary
- Recent accepted submissions viewer
- Mock interview problem picker with timer

## How It Works

The backend sends GraphQL requests to LeetCode and analyzes the returned profile data using heuristic rules such as:

- unusually high hard acceptance behavior
- contest mismatch against problem volume
- burst solving in a short time window
- rapid language switching
- weak fundamentals compared to advanced topics

These signals are combined into an integrity score and status message.

## How to Run

Open PowerShell in this folder and run:

```powershell
.\run.ps1
```

Then open:

```text
http://127.0.0.1:5000
```

If PowerShell blocks the script, use:

```powershell
powershell -ExecutionPolicy Bypass -File .\run.ps1
```

## Notes About This Workspace

This machine did not have a normal Python setup available on PATH, so the project is configured to run using:

- the available Blender Python runtime
- local dependencies stored inside `pydeps/`

That is why `run.ps1` exists and should be used as the main start command in this workspace.

## Default API Route

- Home page: `/`
- Analyze route: `/api/analyze?username=<leetcode_username>`

Example:

```text
/api/analyze?username=lee215
```

## Production Notes

For a cleaner deployment on another machine, you can:

1. Install Python 3.10+
2. Run `pip install -r requirements.txt`
3. Start with `python server.py`

In that case, `pydeps/` and the Blender Python dependency are not needed.

## Future Improvements

- add caching for repeated usernames
- add rate-limit handling for LeetCode API calls
- add export/shareable report support
- add deeper contest analysis
- add deployment config for Render, Railway, or VPS hosting
