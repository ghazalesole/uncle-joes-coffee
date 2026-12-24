# Coffee shop checks in SQLite

These offline examples use fictional data to reconcile three point-of-sale
formats against a closing report and [detect a burst of one-star reviews](#when-should-a-manager-check-reviews).
I added them for the portfolio so anyone can try the checks without access
to the course data or cloud environment.

Run the commands from the repository root using Python 3.9 or newer. The
alert query uses window functions supported by SQLite 3.25 or newer. On
Windows, `py -3` can replace `python`.

## Can a store trust its daily sales total?

```sh
python demo/run.py
```

Each run creates a fresh database in memory. No cloud account, network access
or package installation is needed. The nine orders total **$51.60** across
three stores and two days. The last line should read `6/6 store-days matched.`

### Try losing a receipt

```sh
python demo/run.py --drop-order
```

This deliberately removes a $5.80 receipt from the cleaned orders. The command
exits with code 1 and flags just one row. The two values in each pair are the
calculated total and the expected total, respectively.

```text
Date        Store    Orders   Sales       Result
2025-01-15  Harbor   1/2      420/1000    MISMATCH
```

Harbor reported two transactions worth $10.00, but the dashboard would show
only one worth $4.20. A manager could hold that day's report and check the
Harbor counter export for a missing receipt. Running the first command again
restores all six matches.

### How the sales check works

1. [Load the fixtures](fixtures.sql). The closing totals are entered separately
   so the audit has an independent target.
2. [Normalize orders](normalize.sql). Store money in integer cents to avoid
   rounding errors. The key includes date, store, source and order identifier
   because local ticket numbers can repeat.
3. [Reconcile by store and day](audit.sql). Compare both order count and
   sales. Include every store and date present in either input so that a
   missing group remains visible.

| Input | Source row | Calculation |
| --- | --- | --- |
| Counter | Receipt | Use the amount paid. |
| Kiosk | Ticket line | Multiply price by units and group lines by ticket. |
| App | Order | Subtract the discount and use the local payment date. |

The example assumes a common currency, local dates and at least one order for
each expected store-day. It excludes refunds, tax, tips and late corrections.
Matching totals cannot identify offsetting errors within the same store-day.
A real deployment could compare receipt IDs and check an operating calendar
to detect dates missing from both inputs.

## When should a manager check reviews?

```sh
python demo/alert.py
```

**Two checks meet the threshold during one incident.** A manager would
review the comments when the incident opens and follow up on the same case
if it stays active.

The [replay](alert.py) checks each store every 15 minutes on June 4, 2025.
The [SQL query](alert.sql) flags a store with at least two distinct one-star
reviews in the past 60 minutes. Both endpoints count.

| UTC | Pier count | Pier event | What changed |
| --- | --- | --- | --- |
| 08:30 | 1 | IDLE | Two deliveries of the same review count once. |
| 08:45 | 2 | OPENED | A second review arrives exactly at check time. |
| 09:00 | 2 | ACTIVE | The 08:00 review is exactly an hour old. |
| 09:15 | 1 | CLEARED | The first review has left the window. |

Park stays below the threshold throughout. A four-star review there does
not count toward the trigger. A cleared alert means the count fell below
two. A manager would still need to check whether the customer issue was resolved.

### Try a second incident

```sh
python demo/alert.py --reopen
```

A third one-star review arrives at Pier at 09:26. The 08:45 review still
counts at 09:30, so the pair opens **Pier-2**. The incident stays active at
09:45 and clears at 10:00. Over seven checks at each store, four checks
meet the threshold and two incidents open.

### How the query tracks incidents

1. Pair every scheduled check with every store in the fixture. A left join
   keeps rows for quiet windows so an incident can clear.
2. Count distinct review IDs per store and window. Use `LAG` within each store
   to compare that count with the previous check.
3. Count openings with a running sum. Each incident retains its store and
   sequence number through the check that clears it.

The replay assumes timely delivery, a consistent rating and timestamp for
each review ID, and no active incidents before the first check. It uses
the fixture as a store list, so stores missing from the entire feed are
invisible. A deployed system would need a store directory and saved state
across runs. The demo sends no notifications.

## Run the tests

```sh
python -m unittest discover -s demo -v
```

The [sales tests](test_audit.py) cover missing receipts, offsetting errors and
duplicate keys. The [review tests](test_alert.py) cover duplicate deliveries,
both window boundaries, store separation, repeated checks, clearing and
reopening.
