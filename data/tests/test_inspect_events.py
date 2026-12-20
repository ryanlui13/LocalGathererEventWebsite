import sqlite3
from data.event_database import DB_PATH

with sqlite3.connect(DB_PATH) as conn:
    columns = [
        row[1]
        for row in conn.execute("PRAGMA table_info(user_events)")
    ]

    if "event_type" not in columns:
        conn.execute(
            "ALTER TABLE user_events ADD COLUMN event_type TEXT"
        )
        print("Added event_type column.")
    else:
        print("event_type already exists.")

def test_database_exists():
    assert DB_PATH.exists()

def test_user_events_table_exists():
    with sqlite3.connect(DB_PATH) as conn:
        result = conn.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            AND name = 'user_events'
        """).fetchone()

    assert result is not None