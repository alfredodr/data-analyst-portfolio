-- Question: how much did the University of Miami's Giving Day grow, using only published figures?
-- is_minimum = 1 means the source says "more than", so the true value is higher.

-- 1. Find totals that were published more than once with different values
SELECT edition, metric, MIN(value) AS lowest, MAX(value) AS highest,
       MAX(value) - MIN(value) AS difference
FROM published_figures
GROUP BY edition, metric
HAVING COUNT(DISTINCT value) > 1;

-- 2. Growth from 2021 to 2022, measured against each published version of 2021.
--    Donors and gifts stay separate: one donor can make several gifts.
--    If only 2022 is "more than", growth is at least this much. If both years are, it is approximate.
SELECT a.metric, a.version AS version_2021, a.value AS value_2021, b.value AS value_2022,
       ROUND(100.0 * (b.value - a.value) / a.value, 0) AS growth_pct,
       CASE WHEN a.is_minimum = 1 THEN 'approximate'
            WHEN b.is_minimum = 1 THEN 'at least'
            ELSE 'exact' END AS reading
FROM published_figures a
JOIN published_figures b ON b.metric = a.metric AND b.edition = 4
WHERE a.edition = 3
ORDER BY a.metric, a.version;

-- 3. Two weeks before the 2026 event, the university reported more than $19 million raised since 2019.
--    Source: https://news.miami.edu/philanthropy/stories/2026/03/giving-day-2026.html
--    Subtracting the four published years leaves a rough estimate for 2023 and 2025 combined.
--    It is rough because the total and the 2022 figure are both published as "more than".
WITH latest AS (
    SELECT edition, value,
           ROW_NUMBER() OVER (PARTITION BY edition ORDER BY version DESC) AS newest_first
    FROM published_figures
    WHERE metric = 'dollars' AND edition < 7
)
SELECT SUM(value) AS four_published_years,
       19000000 - SUM(value) AS estimate_2023_and_2025
FROM latest
WHERE newest_first = 1;
