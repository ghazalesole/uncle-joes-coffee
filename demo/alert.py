"""Replay store-level review alerts in a fictional UTC dataset."""

import argparse
import sqlite3
from contextlib import closing
from datetime import datetime, timedelta
from pathlib import Path
from typing import NamedTuple, Optional

QUERY = Path(__file__).with_name("alert.sql").read_text(encoding="utf-8")
START = datetime(2025, 6, 4, 8, 30)
REVIEWS = [
    ("Pier", "P1", 1, "2025-06-04 08:00:00"),
    ("Pier", "P1", 1, "2025-06-04 08:00:00"),  # Same review delivered twice.
    ("Park", "K1", 1, "2025-06-04 08:10:00"),
    ("Park", "K2", 4, "2025-06-04 08:20:00"),
    ("Pier", "P2", 1, "2025-06-04 08:45:00"),
]
THIRD_REVIEW = ("Pier", "P3", 1, "2025-06-04 09:26:00")


class Check(NamedTuple):
    checked_at: str
    store: str
    one_stars: int
    event: str
    incident_no: Optional[int]


def incident_log(reviews=REVIEWS, periods=4):
    """Yield one check per store and quarter hour, starting at 08:30 UTC."""
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute("CREATE TABLE checks (checked_at TEXT PRIMARY KEY)")
        times = [START + timedelta(minutes=15 * i) for i in range(periods)]
        db.executemany("INSERT INTO checks VALUES (?)", [(t.isoformat(sep=" "),) for t in times])
        db.execute("""CREATE TABLE reviews (
            store TEXT NOT NULL, review_id TEXT NOT NULL,
            stars INTEGER NOT NULL CHECK (stars BETWEEN 1 AND 5), posted_at TEXT NOT NULL
        )""")
        db.executemany("INSERT INTO reviews VALUES (?, ?, ?, ?)", reviews)
        for row in db.execute(QUERY):
            yield Check(*row)


def replay(reviews=REVIEWS):
    """Return a simple ALERT or CLEAR status for each of the four checks."""
    for check in incident_log(reviews):
        status = "ALERT" if check.event in ("OPENED", "ACTIVE") else "CLEAR"
        yield check.checked_at[11:16], check.store, check.one_stars, status


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reopen", action="store_true",
                        help="add a third one-star review and follow the second incident")
    args = parser.parse_args()
    reviews = REVIEWS + [THIRD_REVIEW] if args.reopen else REVIEWS
    rows = list(incident_log(reviews, periods=7 if args.reopen else 4))

    print("Synthetic review checks | 2025-06-04 UTC")
    print("Time   Store   One-star reviews   Event     Incident")
    for time, store, count, event, number in rows:
        incident = f"{store}-{number}" if number is not None else "-"
        print(f"{time[11:16]}  {store:<7} {count:>16}   {event:<9} {incident}")

    flagged = sum(row.event in ("OPENED", "ACTIVE") for row in rows)
    opened = sum(row.event == "OPENED" for row in rows)
    print(f"Checks at or above threshold = {flagged} | Incidents opened = {opened}")


if __name__ == "__main__":
    main()
