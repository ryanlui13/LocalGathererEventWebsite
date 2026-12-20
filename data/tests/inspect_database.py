
import sqlite3
from data.event_database import DB_PATH

with sqlite3.connect(DB_PATH) as conn:
    columns = [
        row[1]
        for row in conn.execute("PRAGMA table_info(user_events)")
    ]

    event_count = conn.execute(
        "SELECT COUNT(*) FROM user_events"
    ).fetchone()[0]

    typed_count = conn.execute("""
        SELECT COUNT(*)
        FROM user_events
        WHERE event_type IS NOT NULL
        AND TRIM(event_type) != ''
    """).fetchone()[0]

print("Database:", DB_PATH)
print("Columns:", columns)
print("Event count:", event_count)
print("Events with event_type:", typed_count)