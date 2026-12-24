-- Each row represents a scheduled check at one store. Times are UTC.
-- Retain quiet windows so the first check below threshold can close an incident.
WITH stores AS (
    SELECT DISTINCT store FROM reviews
),
counts AS (
    SELECT c.checked_at, s.store, COUNT(DISTINCT r.review_id) AS one_stars
    FROM checks AS c
    CROSS JOIN stores AS s
    LEFT JOIN reviews AS r
      ON r.store = s.store
     AND r.stars = 1
     AND r.posted_at BETWEEN datetime(c.checked_at, '-60 minutes') AND c.checked_at
    GROUP BY c.checked_at, s.store
),
history AS (
    SELECT *, LAG(one_stars, 1, 0) OVER (
        PARTITION BY store ORDER BY checked_at
    ) AS previous_count
    FROM counts
),
events AS (
    SELECT checked_at, store, one_stars,
           CASE
               WHEN one_stars >= 2 AND previous_count < 2 THEN 'OPENED'
               WHEN one_stars >= 2 THEN 'ACTIVE'
               WHEN previous_count >= 2 THEN 'CLEARED'
               ELSE 'IDLE'
           END AS event
    FROM history
)
-- The incident number advances only on OPENED and stays visible on CLEARED.
SELECT checked_at, store, one_stars, event,
       CASE WHEN event <> 'IDLE' THEN
           SUM(CASE WHEN event = 'OPENED' THEN 1 ELSE 0 END) OVER (
               PARTITION BY store ORDER BY checked_at
               ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
           )
       END AS incident_no
FROM events
ORDER BY checked_at, store;
