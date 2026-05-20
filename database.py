import json
import os
import sqlite3
from datetime import datetime

conn = sqlite3.connect("quotes_bot.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS statistics (
    user_id TEXT,
    random_quotes INTEGER DEFAULT 0,
    saved_quotes INTEGER DEFAULT 0
)
""")
conn.commit()

def update_stats(user_id, stat_type):
    cursor.execute("SELECT * FROM statistics WHERE user_id=?", (user_id,))
    user = cursor.fetchone()

    if not user:
        cursor.execute("""
        INSERT INTO statistics (user_id, random_quotes, saved_quotes)
        VALUES (?, 0, 0)
        """, (user_id,))
        conn.commit()

    if stat_type == "random":
        cursor.execute("""
        UPDATE statistics SET random_quotes = random_quotes + 1 WHERE user_id=?
        """, (user_id,))
    elif stat_type == "saved":
        cursor.execute("""
        UPDATE statistics SET saved_quotes = saved_quotes + 1 WHERE user_id=?
        """, (user_id,))
    conn.commit()

def get_stats(user_id):
    cursor.execute("""
    SELECT random_quotes, saved_quotes FROM statistics WHERE user_id=?
    """, (user_id,))
    return cursor.fetchone()

def load_quotes():
    try:
        with open("quotes.json", "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        default = [
            {"id": 1, "text": "Be the change you wish to see in the world", "author": "Mahatma Gandhi"},
            {"id": 2, "text": "Life is what happens when you're busy making other plans", "author": "John Lennon"},
            {"id": 3, "text": "The only way to do great work is to love what you do", "author": "Steve Jobs"}
        ]
        with open("quotes.json", "w", encoding="utf-8") as f:
            json.dump(default, f, ensure_ascii=False, indent=2)
        return default

def load_favorites():
    if not os.path.exists("favorites.json"):
        return {}
    try:
        with open("favorites.json", "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, list):
                return {}
            return data
    except (json.JSONDecodeError, ValueError):
        return {}

def save_favorites(user_favorites):
    with open("favorites.json", "w", encoding="utf-8") as f:
        json.dump(user_favorites, f, ensure_ascii=False, indent=2)

def get_daily_quote(quotes_data):
    day = datetime.now().timetuple().tm_yday
    return quotes_data[day % len(quotes_data)]