import sqlite3
from pathlib import Path
from datetime import datetime

DB_PATH = Path(__file__).resolve().parents[1] / "home_automation.db"


def _connect():
    return sqlite3.connect(DB_PATH)


def initialize_db():
    with _connect() as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                device TEXT NOT NULL,
                command TEXT NOT NULL,
                result TEXT NOT NULL,
                details TEXT NOT NULL
            )
        """)
        con.execute("""
            CREATE TABLE IF NOT EXISTS communication_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                command_id TEXT NOT NULL,
                packet TEXT NOT NULL,
                response TEXT NOT NULL,
                status TEXT NOT NULL,
                latency_ms REAL NOT NULL,
                device TEXT NOT NULL
            )
        """)


def log_event(device, command, result, details):
    with _connect() as con:
        con.execute(
            "INSERT INTO events(timestamp, device, command, result, details) VALUES (?, ?, ?, ?, ?)",
            (
                datetime.now().isoformat(timespec="seconds"),
                str(device),
                str(command),
                str(result),
                str(details),
            ),
        )


def log_communication(command_id, packet, response, status, latency_ms, device):
    with _connect() as con:
        con.execute(
            """INSERT INTO communication_events
               (timestamp, command_id, packet, response, status, latency_ms, device)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (
                datetime.now().isoformat(timespec="seconds"),
                str(command_id),
                str(packet),
                str(response),
                str(status),
                float(latency_ms),
                str(device),
            ),
        )


def get_recent_events(limit=20):
    with _connect() as con:
        rows = con.execute(
            "SELECT timestamp, device, command, result, details "
            "FROM events ORDER BY id DESC LIMIT ?",
            (int(limit),),
        ).fetchall()
    return [
        {
            "Timestamp": row[0],
            "Device": row[1],
            "Command": row[2],
            "Result": row[3],
            "Details": row[4],
        }
        for row in rows
    ]


def get_recent_communications(limit=15):
    with _connect() as con:
        rows = con.execute(
            """SELECT timestamp, command_id, packet, response, status, latency_ms, device
               FROM communication_events ORDER BY id DESC LIMIT ?""",
            (int(limit),),
        ).fetchall()
    return [
        {
            "Timestamp": row[0],
            "Command ID": row[1],
            "Packet": row[2],
            "Response": row[3],
            "Status": row[4],
            "Latency (ms)": row[5],
            "Device": row[6],
        }
        for row in rows
    ]
