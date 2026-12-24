"""Run the synthetic coffee shop audit in a fresh in-memory SQLite database."""

import argparse
import sqlite3
from contextlib import closing
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(db):
    db.row_factory = sqlite3.Row
    for script in ("fixtures.sql", "normalize.sql"):
        db.executescript((HERE / script).read_text(encoding="utf-8"))


def audit(db):
    return db.execute((HERE / "audit.sql").read_text(encoding="utf-8")).fetchall()


def pair(actual, expected):
    return "/".join("-" if value is None else str(value) for value in (actual, expected))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--drop-order", action="store_true",
                        help="delete a clean order to demonstrate a failing check")
    args = parser.parse_args()
    with closing(sqlite3.connect(":memory:")) as db:
        load(db)
        if args.drop_order:
            db.execute("DELETE FROM orders WHERE day='2025-01-15' "
                       "AND store='Harbor' AND source='counter' AND order_id='02'")
        rows = audit(db)

    print("Synthetic audit | actual/expected | sales in cents")
    print("Date        Store    Orders   Sales       Result")
    for day, store, n, target_n, cents, target_cents, status in rows:
        print(f"{day}  {store:<7}  {pair(n, target_n):<7}  "
              f"{pair(cents, target_cents):<10}  {status}")
    passed = sum(row["status"] == "PASS" for row in rows)
    print(f"{passed}/{len(rows)} store-days matched.")
    return 0 if rows and passed == len(rows) else 1


if __name__ == "__main__":
    raise SystemExit(main())
