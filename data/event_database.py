import sqlite3
from pathlib import Path

#Not tested yet

DB_PATH = Path(__file__).resolve().parent / "sqlite.db"   # adjust to where sqlite.db lives
def create_tables():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS user_events (
                event_id        INTEGER PRIMARY KEY AUTOINCREMENT,
                event_name      TEXT NOT NULL,
                start_date_time TEXT NOT NULL,
                end_date_time   TEXT,
                event_location  TEXT,
                zip_code        TEXT,
                borough         TEXT,
                created_by  INTEGER NOT NULL,
                created_at      TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
if __name__ == "__main__": # need to be fix and dicuss, it should be setup from the startup code.
    create_tables()
    print("Tables created.")
      
def add_user_event(event_name, start_date_time, created_by,
                   end_date_time=None, event_location=None, zip_code=None, borough=None):
    with sqlite3.connect(DB_PATH) as conn:          # commits automatically at the end
        cursor = conn.execute(
            """INSERT INTO user_events
               (event_name, start_date_time, end_date_time, event_location,
                zip_code, borough, created_by)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (event_name, start_date_time, end_date_time, event_location,
             zip_code, borough, created_by),
        )
        return cursor.lastrowid                     # the new event's ID

def update_event_name(event_id, new_name, user_id):
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        row = conn.execute(
            "SELECT created_by FROM user_events WHERE event_id = ?",
            (event_id,),
        ).fetchone()

        if row is None:
            return "not_found"
        if row["created_by"] != user_id:
            return "forbidden"

        conn.execute(
            "UPDATE user_events SET event_name = ? WHERE event_id = ?",
            (new_name, event_id),
        )
        return "updated"

def update_start_data_time(event_id, new_time):
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        row = conn.execute(
            "SELECT created_by FROM user_events WHERE event_id = ?",
            (event_id,),
        ).fetchone()

        if row is None:
            return "not_found"
        if row["created_by"] != user_id:
            return "forbidden"

        conn.execute(
            "UPDATE user_events SET start_data_time = ? WHERE event_id = ?",
            (new_time, event_id),
        )
        return "updated" 

def update_end_data_time(event_id, new_time):
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        row = conn.execute(
            "SELECT created_by FROM user_events WHERE event_id = ?",
            (event_id,),
        ).fetchone()

        if row is None:
            return "not_found"
        if row["created_by"] != user_id:
            return "forbidden"

        conn.execute(
            "UPDATE user_events SET end_data_time = ? WHERE event_id = ?",
            (new_time, event_id),
        )
        return "updated"

def update_event_location(event_id, new_location, new_borough=None, new_zip_code=None):
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        row = conn.execute(
            "SELECT created_by FROM user_events WHERE event_id = ?",
            (event_id,),
        ).fetchone()

        if row is None:
            return "not_found"
        if row["created_by"] != user_id:
            return "forbidden"

        conn.execute(
            """UPDATE user_events
               SET event_location = ?,
                   borough  = COALESCE(?, borough),
                   zip_code = COALESCE(?, zip_code)
               WHERE event_id = ?""",
            (new_location, new_borough, new_zip_code, event_id),
        )
        return "updated"

def get_event(event_id):
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        row = conn.execute(
            "SELECT * FROM user_events WHERE event_id = ?",
            (event_id,),
        ).fetchone()
        return dict(row) if row else None

def get_all_events():
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            "SELECT * FROM user_events ORDER BY start_date_time"
        ).fetchall()
        return [dict(row) for row in rows]

def delete_event(event_id, user_id):
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        row = conn.execute(
            "SELECT created_by FROM user_events WHERE event_id = ?",
            (event_id,),
        ).fetchone()

        if row is None:
            return "not_found"
        if row["created_by"] != user_id:
            return "forbidden"

        conn.execute("DELETE FROM user_events WHERE event_id = ?", (event_id,))
        return "deleted"
