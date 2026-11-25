import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "sqlite.db"   # adjust to where sqlite.db lives
def create_tables():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS user_events (
                event_id        INTEGER PRIMARY KEY AUTOINCREMENT,
                event_name      TEXT NOT NULL,
                max_capacity    INTEGER NOT NULL,
                start_date_time TEXT NOT NULL,
                end_date_time   TEXT,
                event_location  TEXT,
                zip_code        TEXT,
                borough         TEXT,
                organizer_id    INTEGER NOT NULL,
                created_at      TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
if __name__ == "__main__": # need to be fix and dicuss, it should be setup from the startup code.
    create_tables()
    print("Tables created.")
      
def add_user_event(event_name, start_date_time, organizer_id,
                   end_date_time=None, event_location=None, zip_code=None, borough=None):
    with sqlite3.connect(DB_PATH) as conn:          # commits automatically at the end
        cursor = conn.execute(
            """INSERT INTO user_events
               (event_name, start_date_time, end_date_time, event_location,
                zip_code, borough, organizer_id)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (event_name, start_date_time, end_date_time, event_location,
             zip_code, borough, organizer_id),
        )
        return cursor.lastrowid                     # the new event's ID

def get_user_event(event_id):
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row

        cursor = conn.execute(
            "SELECT * FROM user_events WHERE event_id = ?",
            (event_id,)
        )

        event = cursor.fetchone()

        if event is None:
            return None

        return dict(event)