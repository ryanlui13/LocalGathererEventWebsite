import sqlite3
import json 
import os
from pathlib import Path

#Not tested yet

DB_PATH = Path(__file__).resolve().parent / "sqlite.db"   # adjust to where sqlite.db lives
def create_tables():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS user_events (
                event_id TEXT PRIMARY KEY,
                event_name TEXT NOT NULL,
                event_type TEXT,
                max_capacity INTEGER,
                open_registration TEXT,
                start_date_time TEXT NOT NULL,
                end_date_time TEXT,
                event_location TEXT,
                zip_code TEXT,
                borough TEXT,
                description TEXT,
                organizer_id INTEGER,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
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

        conn.execute("""
            CREATE TABLE IF NOT EXISTS friend_requests (
                request_id INTEGER PRIMARY KEY AUTOINCREMENT,
                sender_id INTEGER NOT NULL,
                receiver_id INTEGER NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending'
                    CHECK (status IN ('pending', 'accepted', 'rejected')),
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                UNIQUE (sender_id, receiver_id)
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS friends (
                user_id INTEGER NOT NULL,
                friend_id INTEGER NOT NULL,
                PRIMARY KEY (user_id, friend_id),
                CHECK (user_id != friend_id) 
            )
        """)

#add data to sql database
# add data to SQL database
def insert_parks_events(events_df):
    with sqlite3.connect(DB_PATH) as conn:
        conn.executemany(
            """
            INSERT OR REPLACE INTO user_events (
                event_id,
                event_name,
                event_type,
                max_capacity,
                open_registration,
                start_date_time,
                end_date_time,
                event_location,
                zip_code,
                description,
                organizer_id
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [
                (
                    str(row.event_id),
                    row.event_name,
                    row.event_type,
                    row.max_capacity,
                    row.open_registration,
                    row.start_date_time,
                    row.end_date_time,
                    row.event_location,
                    row.zip_code,
                    row.description,
                    row.organizer_id
                )
                for row in events_df.itertuples(index=False)
            ]
        )

    print(f"Inserted {len(events_df)} NYC Parks events.")


def reset_database():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("PRAGMA foreign_keys = OFF")

        conn.execute("DROP TABLE IF EXISTS event_rsvps")
        conn.execute("DROP TABLE IF EXISTS friend_requests")
        conn.execute("DROP TABLE IF EXISTS friends")
        conn.execute("DROP TABLE IF EXISTS user_events")
        conn.execute("DROP TABLE IF EXISTS users")

    print("Old tables deleted.")

with sqlite3.connect(DB_PATH) as conn:
    cursor = conn.execute("PRAGMA table_info(user_events)")
    for column in cursor.fetchall():
        print(column)

if __name__ == "__main__":
    reset_database()
    create_tables()
    print("Fresh database created.")
    
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute("""
            SELECT event_id, event_name
            FROM user_events
            LIMIT 5
        """)

        rows = cursor.fetchall()
        count = conn.execute(
            "SELECT COUNT(*) FROM user_events"
        ).fetchone()

        print("Number of events:", count[0])

        columns = conn.execute(
            "PRAGMA table_info(user_events)"
        ).fetchall()

        for column in columns:
            print(column)

        for row in rows:
            print(row)
    #with sqlite3.connect(DB_PATH) as conn:
    #    conn.execute("""
    #        ALTER TABLE user_events
    #        DROP COLUMN external_event_id
    #    """)

    #    columns = conn.execute(
    #        "PRAGMA table_info(user_events)"
    #    ).fetchall()

    #    for column in columns:
    #        print(column[1])

    #print("Tables created.")
      
#friend request tables
def add_friend_request(sender_id, receiver_id):
    if sender_id == receiver_id:
        return "cannot_friend_self"

    try:
        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.execute(
                """
                INSERT INTO friend_requests (sender_id, receiver_id)
                VALUES (?, ?)
                """,
                (sender_id, receiver_id)
            )
            return cursor.lastrowid

    except sqlite3.IntegrityError:
        return "duplicate_request"

def remove_friend_request(sender_id, receiver_id):
    if sender_id == receiver_id:
        return "cannot_remove_self_request"

    # Sender withdraws an outgoing pending friend request
    try:
        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.execute(
                """
                DELETE FROM friend_requests
                WHERE sender_id = ? AND receiver_id = ?
                AND status = 'pending'
                """,
                (sender_id, receiver_id)
            )

            if cursor.rowcount == 0:
                return "friend_request_not_found"

            return "friend_request_removed"

    except sqlite3.Error as e:
        return f"database_error: {e}"

def approve_friend_requests(sender_id, receiver_id):
    if sender_id == receiver_id:
        return "cannot_approve_self_request"
    try: 
        #request is appvoed
        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.execute("""
                UPDATE friend_requests
                SET status = 'accepted'
                WHERE sender_id = ? AND receiver_id = ?
                AND status = 'pending'    
            """, (sender_id, receiver_id))
            if cursor.rowcount == 0:
                return "friend_request_not_found"


            #insert both sender and receiver into friends table 
            conn.execute("""
                INSERT INTO friends (user_id, friend_id)
                VALUES (?, ?), (?, ?)
            """, (sender_id, receiver_id, receiver_id, sender_id))
            return "friend_request_approved"

    except sqlite3.Error as e:
        return f"datasbase_error: {e}"

def reject_friend_request(sender_id, receiver_id):
    if sender_id == receiver_id:
        return "cannot_reject_self_request"

    try:
        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.execute(
                """
                UPDATE friend_requests
                SET status = 'rejected'
                WHERE sender_id = ? AND receiver_id = ?
                AND status = 'pending'
                """,
                (sender_id, receiver_id)
            )

            if cursor.rowcount == 0:
                return "friend_request_not_found"

            return "friend_request_rejected"

    except sqlite3.Error as e:
        return f"database_error: {e}"

#friend table
def add_friend_to_table(user_id, friend_id):
    if user_id == friend_id:
        return "cannot_add_self"

    try:
        with sqlite3.connect(DB_PATH) as conn:
            conn.execute(
                """
                INSERT INTO friends (user_id, friend_id)
                VALUES (?, ?), (?, ?)
                """,
                (user_id, friend_id, friend_id, user_id)
            )

            return "friend_added"

    except sqlite3.IntegrityError:
        return "friend_already_exists"

    except sqlite3.Error as e:
        return f"database_error: {e}"

def remove_friend_from_table(user_id, friend_id):
    if user_id == friend_id:
        return "cannot_remove_self"

    try:
        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.execute(
                """
                DELETE FROM friends
                WHERE (user_id = ? AND friend_id = ?)
                   OR (user_id = ? AND friend_id = ?)
                """,
                (user_id, friend_id, friend_id, user_id)
            )

            if cursor.rowcount == 0:
                return "friend_not_found"

            return "friend_removed"

    except sqlite3.Error as e:
        return f"database_error: {e}"

def get_friend_ids(user_id):
    try:
        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.execute(
                """
                SELECT friend_id
                FROM friends
                WHERE user_id = ?
                """,
                (user_id,)
            )

            return [row[0] for row in cursor.fetchall()]
    except sqlite3.Error as e:
        return f"database_error: {e}"

def get_friend_names(user_id):
    try:
        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.execute(
                """
                SELECT users.name
                FROM friends
                JOIN users
                    ON friends.friend_id = users.user_id
                WHERE friends.user_id = ?
                """,
                (user_id,)
            )

            return [row[0] for row in cursor.fetchall()]

    except sqlite3.Error as e:
        return f"database_error: {e}"

#event tables 

def add_user_event(event_id, event_name, start_date_time, organizer_id=None, max_capacity=None,
                   end_date_time=None, event_location=None, zip_code=None, borough=None, description=None):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """INSERT INTO user_events
               (event_id, event_name, start_date_time, end_date_time, max_capacity,
                event_location, zip_code, borough, description, organizer_id)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (str(event_id), event_name, start_date_time, end_date_time, max_capacity,
             event_location, zip_code, borough, description, organizer_id),
        )
        return str(event_id)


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
    try:
        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.execute(
                """
                INSERT INTO event_rsvps (event_id, user_id)
                VALUES (?, ?)
                """,
                (event_id, user_id)
            )

            return cursor.lastrowid

    except sqlite3.IntegrityError:
        return "duplicate_rsvp"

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

