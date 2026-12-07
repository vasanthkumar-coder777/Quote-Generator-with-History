# Quote Generator with History

A Flask application that fetches random quotes from DummyJSON, displays the latest quote, and stores quote history in SQLite.

## Features
- Fetches quotes from `https://dummyjson.com/quotes/random` using Python `requests` on the Flask backend.
- Uses an 8-second request timeout.
- Saves quote text, author and fetched timestamp in SQLite.
- Displays the most recent 10 saved quotes.
- Prevents duplicate quote entries using a database unique constraint and a duplicate check.
- Shows a friendly message if the external API is unavailable; the history endpoint remains available.
- History is stored in `quotes.db` and survives server restarts.

## Requirements
- Python 3.10+
- Internet connection to fetch new quotes

## Run on Windows PowerShell

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

If PowerShell blocks activation, run this in the current terminal, then activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Open **http://127.0.0.1:5000** in your browser.

The SQLite database `quotes.db` is created automatically. Keep this file to preserve history.

## API endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/history` | Returns the last 10 saved quotes |
| POST | `/api/quote` | Fetches a quote, saves it if not already saved, and returns updated history |

## Project structure

```text
quote-generator-history/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── templates/
│   └── index.html
└── static/
    ├── style.css
    └── app.js
```

## GitHub submission
Upload the source code, README and a screenshot of the running application. Do not upload `.venv/`, `__pycache__/` or `quotes.db`.
