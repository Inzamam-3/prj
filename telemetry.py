"""Local cost and usage telemetry. Production should use Azure Monitor / App Insights."""
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path


def _db():
    path = Path(os.getenv("LOG_DB", "./.local/monitoring.sqlite3"))
    path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(path)
    con.execute("""CREATE TABLE IF NOT EXISTS events (
        id INTEGER PRIMARY KEY, at TEXT NOT NULL, role TEXT, status TEXT,
        input_tokens INTEGER, output_tokens INTEGER, cost_usd REAL)""")
    return con


def record_event(role: str, question: str, result: dict) -> None:
    # Deliberately do not persist raw prompts, source text, or model answers.
    with _db() as con:
        con.execute("INSERT INTO events(at,role,status,input_tokens,output_tokens,cost_usd) VALUES(?,?,?,?,?,?)",
                    (datetime.now(timezone.utc).isoformat(), role, result.get("status"),
                     result.get("input_tokens", 0), result.get("output_tokens", 0), result.get("cost_usd", 0.0)))


def monthly_cost() -> tuple[float, int]:
    month = datetime.now(timezone.utc).strftime("%Y-%m")
    with _db() as con:
        row = con.execute("SELECT COALESCE(SUM(cost_usd),0), COALESCE(SUM(input_tokens+output_tokens),0) FROM events WHERE substr(at,1,7)=?", (month,)).fetchone()
    return float(row[0]), int(row[1])
