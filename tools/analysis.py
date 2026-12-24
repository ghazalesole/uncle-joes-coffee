"""Summarize saved aggregates. Requires Python 3.9+ with no extra packages."""
from collections import Counter
from datetime import date
from decimal import Decimal as D
from pathlib import Path
import csv

DATA = Path(__file__).resolve().parents[1] / "data"


def read(name):
    with (DATA / (name + ".csv")).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def pos_totals(sources):
    result = {}
    for row in sources:
        name, n, sales = row["pos"], int(row["orders"]), D(row["order_sales_usd"])
        if n <= 0 or sales < 0 or name in result:
            raise ValueError("Invalid or repeated POS totals")
        result[name] = n, sales, sales / n
    count = sum(r[0] for r in result.values())
    total = sum(r[1] for r in result.values())
    return result, (count, total, total / count)


def topic_summary(pairs):
    """Agreement is relative to the original human label on each review ID."""
    counts = Counter()
    for row in pairs:
        record = {k: int(v) for k, v in row.items() if k != "original_topic"}
        n = sum(record[k] for k in ("both_match","gained_match","lost_match","neither_matches"))
        if (min(record.values()) < 0 or record["unique_texts"] > n
                or record["unique_texts"] < max(record["unique_initial_matches"],
                                               record["unique_revised_matches"])):
            raise ValueError("Invalid paired counts")
        counts.update(record)
        counts["reviews"] += n
    counts["initial"] = counts["both_match"] + counts["lost_match"]
    counts["revised"] = counts["both_match"] + counts["gained_match"]
    return counts


def forecast_summary(days, after=None):
    """Signed error = actual minus forecast. A blank actual is never zero."""
    errors = {}
    for row in days:
        day = date.fromisoformat(row["day"])
        if not row["actual_usd"] or (after and day <= after):
            continue
        actual = D(row["actual_usd"])
        point = D(row["forecast_usd"])
        low, high = D(row["lower_80_usd"]), D(row["upper_80_usd"])
        if actual <= 0 or not low <= point <= high or day in errors:
            raise ValueError("Expected positive actuals, unique dates and ordered bounds")
        errors[day] = (actual-point, abs(actual-point)/actual, low<=actual<=high)
    n = len(errors)
    if not n:
        raise ValueError("No scored days")
    signed = [e[0] for e in errors.values()]
    absolute = sum(abs(e) for e in signed)
    return dict(n=n, inside=sum(e[2] for e in errors.values()),
                net=sum(signed), absolute=absolute, mae=absolute/n,
                mape=sum(e[1] for e in errors.values())/n,
                low=sum(e>0 for e in signed), high=sum(e<0 for e in signed),
                max_dollars=max(errors,key=lambda k:abs(errors[k][0])),
                max_percent=max(errors,key=lambda k:errors[k][1]))


def first_qualifying_check(events, threshold):
    """Compare only the stored retrospective windows, never notification times."""
    if threshold < 1:
        raise ValueError("Threshold must be positive")
    rows = [r for r in events if r["stage"] == "Reconstructed check"]
    return min((r["dec_3_2026_et"] for r in rows
                if int(r["one_star_reviews_cumulative"]) >= threshold), default=None)


def main():
    sources, combined = pos_totals(read("pos"))
    print("November 8 snapshot | orders, sales, average order value")
    for name, (count, total, average) in [*sources.items(), ("All", combined)]:
        print(f"{name:12} {count:8,}  ${total:12,.2f}  ${average:.2f}")
    events = read("incident")
    print("\nFirst qualifying reconstructed check (Eastern)")
    for threshold in (2,3,8,9):
        print(threshold, first_qualifying_check(events, threshold) or "Neither check")
    t = topic_summary(read("topic_pairs"))
    print(f"\nTopic agreement | {t['initial']} to {t['revised']} of {t['reviews']} "
          f"({t['gained_match']} gained, {t['lost_match']} lost)")
    print(f"Unique texts | {t['unique_initial_matches']} to {t['unique_revised_matches']} "
          f"of {t['unique_texts']}")
    for cutoff in (None, date(2026,11,30)):
        s = forecast_summary(read("forecast"), after=cutoff)
        print(f"\n{str(cutoff and 'Dec 1–10' or 'Nov 30–Dec 10')} | "
              f"{s['inside']}/{s['n']} in range | MAE ${s['mae']:,.2f} | MAPE {s['mape']:.2%}")
        print(f"Net actual minus forecast ${s['net']:,.2f} | "
              f"Sum of absolute daily errors ${s['absolute']:,.2f}")


if __name__ == "__main__":
    main()
