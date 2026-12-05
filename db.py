import sqlite3
import os
from datetime import datetime
from kivy.app import App

# Правильный путь для Android (сохраняет базу в папку приложения)
DB_PATH = os.path.join(App.get_running_app().user_data_dir, "passwords.db")

def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            password TEXT NOT NULL,
            strength TEXT,
            created_at TEXT
        )
    """)
    conn.commit()
    conn.close()

def add_password(title, password, strength):
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        "INSERT INTO history (title, password, strength, created_at) VALUES (?, ?, ?, ?)",
        (title, password, strength, datetime.now().strftime("%d.%m %H:%M"))
    )
    conn.execute("""
        DELETE FROM history WHERE id NOT IN (
            SELECT id FROM history ORDER BY id DESC LIMIT 20
        )
    """)
    conn.commit()
    conn.close()

def get_history():
    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute(
        "SELECT title, password, strength, created_at FROM history ORDER BY id DESC"
    ).fetchall()
    conn.close()
    return rows

def clear_history():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("DELETE FROM history")
    conn.commit()
    conn.close()
