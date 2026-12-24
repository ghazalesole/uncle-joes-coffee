-- A ticket number may repeat at another store or on a different day.
CREATE TABLE orders (
    day TEXT NOT NULL,
    store TEXT NOT NULL,
    source TEXT NOT NULL,
    order_id TEXT NOT NULL,
    sales_cents INTEGER NOT NULL CHECK (typeof(sales_cents) = 'integer'),
    PRIMARY KEY (day, store, source, order_id)
);

INSERT INTO orders (day, store, source, order_id, sales_cents)
SELECT sale_date, store, 'counter', receipt, paid_cents
FROM counter
UNION ALL
SELECT substr(local_date, 7, 4) || '-' || substr(local_date, 1, 2) || '-' ||
       substr(local_date, 4, 2),
       branch, 'kiosk', ticket, SUM(units * unit_cents)
FROM kiosk
GROUP BY local_date, branch, ticket
UNION ALL
SELECT date(paid_at), shop, 'app', reference, gross_cents - discount_cents
FROM app;
