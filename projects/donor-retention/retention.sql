-- Is each donor new, retained or reactivated each fiscal year, and what share of last year's donors gave again?
-- Example query written for this portfolio. Table and column names are not the university's.
--
-- Rules
--   The fiscal year starts on June 1 and is named for the year it ends: June 1, 2024 is in fiscal year 2025.
--   New: first gift ever. Retained: also gave the year before. Reactivated: gave before, but not the year before.
--   Lapsed: gave the year before, but not this year.
--   Retention rate: retained donors divided by everyone who gave the year before.
--   Event registrations are not gifts. Several gifts in one year count as one donor.
-- Limits: "new" is only right if the table holds every past gift, and the latest year is only final once it has ended.

WITH donor_years AS (                        -- one row per donor per fiscal year with a gift
    SELECT DISTINCT constituent_id,
           CAST(SUBSTR(gift_date, 1, 4) AS INTEGER)
             + CASE WHEN SUBSTR(gift_date, 6, 2) >= '06' THEN 1 ELSE 0 END AS fiscal_year
    FROM transactions
    WHERE type = 'gift'
),
labeled AS (
    SELECT fiscal_year,
           CASE LAG(fiscal_year) OVER (PARTITION BY constituent_id ORDER BY fiscal_year)
               WHEN fiscal_year - 1 THEN 'retained'
               ELSE CASE WHEN ROW_NUMBER() OVER (PARTITION BY constituent_id ORDER BY fiscal_year) = 1
                         THEN 'new' ELSE 'reactivated' END
           END AS status
    FROM donor_years
),
by_year AS (
    SELECT fiscal_year,
           COUNT(*)                                                 AS donors,
           SUM(CASE WHEN status = 'new' THEN 1 ELSE 0 END)          AS new_donors,
           SUM(CASE WHEN status = 'retained' THEN 1 ELSE 0 END)     AS retained,
           SUM(CASE WHEN status = 'reactivated' THEN 1 ELSE 0 END)  AS reactivated
    FROM labeled
    GROUP BY fiscal_year
)
SELECT y.fiscal_year, y.donors, y.new_donors, y.retained, y.reactivated,
       p.donors - y.retained                        AS lapsed,
       ROUND(100.0 * y.retained / p.donors, 1)      AS retention_rate
FROM by_year y
LEFT JOIN by_year p ON p.fiscal_year = y.fiscal_year - 1   -- empty when nobody gave the year before
ORDER BY y.fiscal_year;
