from flask import Flask, jsonify, render_template
import sqlite3
from pathlib import Path
from datetime import datetime, timezone
import requests

app = Flask(__name__)
DB_PATH = Path(__file__).parent / "quotes.db"
QUOTE_API = "https://dummyjson.com/quotes/random"
REQUEST_TIMEOUT = 8

def connect_db():
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    return db

def init_db():
    with connect_db() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS quote_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                text TEXT NOT NULL,
                author TEXT NOT NULL,
                fetched_at TEXT NOT NULL,
                UNIQUE(text, author)
            )
        """)

def get_history(limit=10):
    with connect_db() as db:
        rows = db.execute(
            "SELECT id, text, author, fetched_at FROM quote_history ORDER BY id DESC LIMIT ?",
            (limit,)
        ).fetchall()
    return [dict(row) for row in rows]

@app.get("/")
def home():
    return render_template("index.html")

@app.get("/api/history")
def history():
    return jsonify(get_history())

@app.post("/api/quote")
def new_quote():
    try:
        response = requests.get(QUOTE_API, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        data = response.json()
        quote_text = str(data.get("quote", "")).strip()
        author = str(data.get("author", "Unknown")).strip() or "Unknown"
        if not quote_text:
            raise ValueError("The quote service returned an empty quote.")

        with connect_db() as db:
            existing = db.execute(
                "SELECT id, text, author, fetched_at FROM quote_history WHERE text = ? AND author = ?",
                (quote_text, author)
            ).fetchone()
            if existing:
                saved_quote = dict(existing)
                duplicate = True
            else:
                fetched_at = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
                cursor = db.execute(
                    "INSERT INTO quote_history (text, author, fetched_at) VALUES (?, ?, ?)",
                    (quote_text, author, fetched_at)
                )
                row = db.execute(
                    "SELECT id, text, author, fetched_at FROM quote_history WHERE id = ?",
                    (cursor.lastrowid,)
                ).fetchone()
                saved_quote = dict(row)
                duplicate = False

        return jsonify({
            "quote": saved_quote,
            "duplicate": duplicate,
            "history": get_history()
        })
    except (requests.RequestException, ValueError, KeyError) as exc:
        return jsonify({
            "error": "We couldn't fetch a new quote right now. Please try again in a moment.",
            "history": get_history()
        }), 503

if __name__ == "__main__":
    init_db()
    app.run(host="127.0.0.1", port=5000, debug=True)
