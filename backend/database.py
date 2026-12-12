"""SQLite database setup and helper functions."""

import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "fitcoach.db")


def get_db():
    """Get a database connection."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # Return rows as dicts
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Create tables if they don't exist."""
    conn = get_db()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL DEFAULT 'Default User',
            age INTEGER,
            gender TEXT,
            weight_kg REAL,
            height_cm REAL,
            activity_level REAL,
            goal TEXT,
            created_at TEXT DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS calculations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            age INTEGER,
            gender TEXT,
            weight_kg REAL,
            height_cm REAL,
            activity_level REAL,
            goal TEXT,
            bmi REAL,
            bmi_category TEXT,
            bmr REAL,
            tdee REAL,
            daily_calories REAL,
            protein_g INTEGER,
            carbs_g INTEGER,
            fat_g INTEGER,
            created_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (user_id) REFERENCES users(id)
        );

        CREATE TABLE IF NOT EXISTS chat_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (user_id) REFERENCES users(id)
        );

        CREATE TABLE IF NOT EXISTS meal_plans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            daily_calories REAL,
            goal TEXT,
            plan_json TEXT,
            created_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (user_id) REFERENCES users(id)
        );
    """)
    # Create default user if not exists
    existing = conn.execute("SELECT id FROM users WHERE id = 1").fetchone()
    if not existing:
        conn.execute("INSERT INTO users (id, name) VALUES (1, 'Default User')")
    conn.commit()
    conn.close()


# --- User ---

def update_user(user_id: int, **kwargs):
    """Update user profile fields."""
    conn = get_db()
    fields = ", ".join(f"{k} = ?" for k in kwargs)
    values = list(kwargs.values()) + [user_id]
    conn.execute(f"UPDATE users SET {fields} WHERE id = ?", values)
    conn.commit()
    conn.close()


def get_user(user_id: int) -> dict | None:
    conn = get_db()
    row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


# --- Calculations ---

def save_calculation(user_id: int, input_data: dict, result: dict):
    """Save a calculation to history."""
    conn = get_db()
    conn.execute("""
        INSERT INTO calculations (user_id, age, gender, weight_kg, height_cm,
            activity_level, goal, bmi, bmi_category, bmr, tdee,
            daily_calories, protein_g, carbs_g, fat_g)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        user_id, input_data["age"], input_data["gender"],
        input_data["weight_kg"], input_data["height_cm"],
        input_data["activity_level"], input_data["goal"],
        result["bmi"], result["bmi_category"], result["bmr"],
        result["tdee"], result["daily_calories"],
        result["protein_g"], result["carbs_g"], result["fat_g"],
    ))
    conn.commit()
    conn.close()


def get_calculations(user_id: int, limit: int = 10) -> list[dict]:
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM calculations WHERE user_id = ? ORDER BY created_at DESC LIMIT ?",
        (user_id, limit)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# --- Chat Messages ---

def save_chat_message(user_id: int, role: str, content: str):
    conn = get_db()
    conn.execute(
        "INSERT INTO chat_messages (user_id, role, content) VALUES (?, ?, ?)",
        (user_id, role, content)
    )
    conn.commit()
    conn.close()


def get_chat_history(user_id: int, limit: int = 50) -> list[dict]:
    conn = get_db()
    rows = conn.execute(
        "SELECT role, content, created_at FROM chat_messages WHERE user_id = ? ORDER BY created_at ASC LIMIT ?",
        (user_id, limit)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def clear_chat_history(user_id: int):
    conn = get_db()
    conn.execute("DELETE FROM chat_messages WHERE user_id = ?", (user_id,))
    conn.commit()
    conn.close()


# --- Meal Plans ---

def save_meal_plan(user_id: int, daily_calories: float, goal: str, plan_json: str):
    conn = get_db()
    conn.execute(
        "INSERT INTO meal_plans (user_id, daily_calories, goal, plan_json) VALUES (?, ?, ?, ?)",
        (user_id, daily_calories, goal, plan_json)
    )
    conn.commit()
    conn.close()


def get_meal_plans(user_id: int, limit: int = 5) -> list[dict]:
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM meal_plans WHERE user_id = ? ORDER BY created_at DESC LIMIT ?",
        (user_id, limit)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]
