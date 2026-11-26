import sqlite3
import json 
from pathlib import Path

#Not tested yet

DB_PATH = Path(__file__).resolve().parent / "sqlite.db"   # adjust to where sqlite.db lives
def create_tables():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS user_events (
                event_id        INTEGER PRIMARY KEY AUTOINCREMENT,
                event_name      TEXT NOT NULL,
                max_capacity    INTEGER NOT NULL,
                open_registration   TEXT,
                start_date_time TEXT NOT NULL,
                end_date_time   TEXT,
                event_location  TEXT,
                zip_code        TEXT,
                borough         TEXT,
                description     TEXT,
                organizer_id  INTEGER NOT NULL,
                created_at      TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                bio TEXT,
                home_zip_code TEXT,
                desired_zip_codes TEXT,
                events_viewed TEXT,
                events_saved TEXT,
                events_attended TEXT,
                events_dismissed TEXT,
                events_rated TEXT,
                hobbies_rated TEXT
            )
        """)

        conn.execute("""
        CREATE TABLE IF NOT EXISTS event_rsvps (
            rsvp_id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            status TEXT NOT NULL DEFAULT 'pending'
                CHECK (status IN ('pending', 'approved', 'rejected')),
            UNIQUE (event_id, user_id)
    )
""")
        
if __name__ == "__main__": # need to be fix and dicuss, it should be setup from the startup code.
    create_tables()

    with sqlite3.connect(DB_PATH) as conn:
        columns = conn.execute("PRAGMA table_info(user_events)").fetchall()

        for column in columns:
            print(column[1])

    print("Tables created.")
      
def add_user_event(event_name, start_date_time, organizer_id, max_capacity,
                   end_date_time=None, event_location=None, zip_code=None, borough=None, description = None):
    with sqlite3.connect(DB_PATH) as conn:          # commits automatically at the end
        cursor = conn.execute(
            """INSERT INTO user_events
               (event_name, start_date_time, end_date_time, max_capacity, event_location,
                zip_code, borough, description, organizer_id)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (event_name, start_date_time, end_date_time, max_capacity, event_location,
             zip_code, borough, description, organizer_id),
        )
        return cursor.lastrowid                     # the new event's ID

def update_event_name(event_id, new_name, user_id):
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        row = conn.execute(
            "SELECT organizer_id FROM user_events WHERE event_id = ?",
            (event_id,),
        ).fetchone()

        if row is None:
            return "not_found"
        if row["organizer_id"] != user_id:
            return "forbidden"

        conn.execute(
            "UPDATE user_events SET event_name = ? WHERE event_id = ?",
            (new_name, event_id),
        )
        return "updated"

def update_start_date_time(event_id, new_time, user_id):
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        row = conn.execute(
            "SELECT organizer_id FROM user_events WHERE event_id = ?",
            (event_id,),
        ).fetchone()

        if row is None:
            return "not_found"
        if row["organizer_id"] != user_id:
            return "forbidden"

        conn.execute(
            "UPDATE user_events SET start_date_time = ? WHERE event_id = ?",
            (new_time, event_id),
        )
        return "updated" 

def update_end_date_time(event_id, new_time, user_id):
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        row = conn.execute(
            "SELECT organizer_id FROM user_events WHERE event_id = ?",
            (event_id,),
        ).fetchone()

        if row is None:
            return "not_found"
        if row["organizer_id"] != user_id:
            return "forbidden"

        conn.execute(
            "UPDATE user_events SET end_date_time = ? WHERE event_id = ?",
            (new_time, event_id),
        )
        return "updated"

def update_event_location(event_id, new_location, user_id, new_borough=None, new_zip_code=None):
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        row = conn.execute(
            "SELECT organizer_id FROM user_events WHERE event_id = ?",
            (event_id,),
        ).fetchone()

        if row is None:
            return "not_found"
        if row["organizer_id"] != user_id:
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

def update_event_description(event_id, new_description, user_id):
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row

        # 1. Find the event's organizer
        row = conn.execute(
            "SELECT organizer_id FROM user_events WHERE event_id = ?",
            (event_id,),
        ).fetchone()

        # 2. Check whether the event exists
        if row is None:
            return "not_found"

        # 3. Check whether the user owns the event
        if row["organizer_id"] != user_id:
            return "forbidden"

        # 4. Update the description
        conn.execute("""
            UPDATE user_events
            SET description = COALESCE(?, description)
            WHERE event_id = ?
        """, (new_description, event_id))

    return "updated"

def update_event_capacity(event_id, new_capacity, user_id):
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
    
        # 1. Find the event's organizer
        row = conn.execute(
            "SELECT organizer_id FROM user_events WHERE event_id = ?",
            (event_id,),
        ).fetchone()
    
        # 2. Check whether the event exists
        if row is None:
            return "not_found"
    
        # 3. Check whether the user owns the event
        if row["organizer_id"] != user_id:
            return "forbidden"
    
        # 4. Update the description
        conn.execute("""
            UPDATE user_events
            SET max_capacity = COALESCE(?, max_capacity)
            WHERE event_id = ?
        """, (new_capacity, event_id))

    print("Rows affected:", conn.total_changes)
    check = conn.execute(
        "SELECT max_capacity FROM user_events WHERE event_id = ?",
        (event_id,)
    ).fetchone()

    print("Capacity inside function:", check["max_capacity"])

    return "updated"

def get_user(user_id):
    #query
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row 
        row = conn.execute("SELECT * FROM users WHERE user_id = ?", (user_id,)).fetchone()

    return dict(row) if row else None 

def add_rsvp(event_id, user_id):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            INSERT INTO event_rsvps (event_id, user_id)
            VALUES (?, ?)
        """, (event_id, user_id))

    return "pending"

def get_rsvp_status(event_id, user_id):
    with sqlite3.connect(DB_PATH) as conn:
        row = conn.execute("""
            SELECT status 
            FROM event_rsvps
            WHERE event_id = ? AND user_id = ?
        """, (event_id, user_id)).fetchone()

    return row[0] if row else None

def get_approved_rsvp_count(event_id):
    #count approved rows from rsvp table
    with sqlite3.connect(DB_PATH) as conn:
        result = conn.execute("""
            SELECT COUNT(*)
            FROM event_rsvps
            WHERE event_id = ?
            AND status = 'approved'
        """, (event_id,)).fetchone()

    return result[0]

#this will fo in host 
def update_rsvp_status(event_id, user_id, new_status):
    if new_status not in ("approved", "rejected"):
        return "invalid_status"

    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute("""
            UPDATE event_rsvps
            SET status = ?
            WHERE event_id = ? AND user_id = ?
        """, (new_status, event_id, user_id))

        if cursor.rowcount == 0:
            return "rsvp_not_found"

    return "updated"

def delete_rsvp(event_id, user_id):
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute("""
            DELETE FROM event_rsvps
            WHERE event_id = ? AND user_id = ?
        """, (event_id, user_id))

        if cursor.rowcount == 0:
            return "rsvp_not_found"

    return "canceled"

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
            "SELECT organizer_id FROM user_events WHERE event_id = ?",
            (event_id,),
        ).fetchone()

        if row is None:
            return "not_found"
        if row["organizer_id"] != user_id:
            return "forbidden"

        conn.execute("DELETE FROM user_events WHERE event_id = ?", (event_id,))
        return "deleted" 