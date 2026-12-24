-- Fictional inputs. All amounts are USD cents, all times are local.
-- The counter exports one row per receipt with the net amount paid.
CREATE TABLE counter (
    sale_date TEXT, store TEXT, receipt TEXT, paid_cents INTEGER,
    PRIMARY KEY (sale_date, store, receipt)
);
INSERT INTO counter VALUES
    ('2025-01-15', 'Harbor', '01', 420),
    ('2025-01-15', 'Harbor', '02', 580),
    ('2025-01-16', 'Harbor', '01', 380);

-- The kiosk supplies item lines and dates in MM/DD/YYYY format.
CREATE TABLE kiosk (
    local_date TEXT, branch TEXT, ticket TEXT, line_no INTEGER,
    units INTEGER, unit_cents INTEGER,
    PRIMARY KEY (local_date, branch, ticket, line_no)
);
INSERT INTO kiosk VALUES
    ('01/15/2025', 'Grove', '01', 1, 2, 365),
    ('01/15/2025', 'Grove', '01', 2, 1, 245),
    ('01/16/2025', 'Grove', '01', 1, 1, 360),
    ('01/16/2025', 'Grove', '02', 1, 2, 310);

-- App orders record discounts separately from the gross amount.
CREATE TABLE app (
    paid_at TEXT, shop TEXT, reference TEXT, gross_cents INTEGER, discount_cents INTEGER,
    PRIMARY KEY (shop, reference)
);
INSERT INTO app VALUES
    ('2025-01-15 08:10:00', 'Mill', 'A1', 725, 75),
    ('2025-01-15 09:25:00', 'Mill', 'A2', 325,  0),
    ('2025-01-16 11:40:00', 'Mill', 'A3', 1000, 150);

-- Hand-entered controls stand in for the totals on a separate closing report.
CREATE TABLE closing_report (
    day TEXT, store TEXT, order_count INTEGER, sales_cents INTEGER,
    PRIMARY KEY (day, store)
);
INSERT INTO closing_report VALUES
    ('2025-01-15', 'Grove',  1,  975),
    ('2025-01-15', 'Harbor', 2, 1000),
    ('2025-01-15', 'Mill',   2,  975),
    ('2025-01-16', 'Grove',  2,  980),
    ('2025-01-16', 'Harbor', 1,  380),
    ('2025-01-16', 'Mill',   1,  850);
