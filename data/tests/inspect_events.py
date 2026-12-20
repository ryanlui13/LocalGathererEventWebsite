import sqlite3
from data.event_database import DB_PATH

with sqlite3.connect(DB_PATH) as conn:
    rows = conn.execute("""
        SELECT event_id, event_name, max_capacity
        FROM user_events
        LIMIT 10
    """).fetchall()

    count = conn.execute(
        "SELECT COUNT(*) FROM user_events"
    ).fetchone()[0]

    print("Number of events:", count)
    print("Events:", rows)

#check event count, event id/names and if records were added
