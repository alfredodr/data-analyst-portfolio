-- How many times was each donor contacted before their first gift, and which channel came last?
-- Example query written for this portfolio. Table and column names are not the university's.
--
-- Rules
--   A contact on the same date as the gift counts as before the gift.
--   If the last two contacts share a date, mail counts as last, because a letter arrives after an email.
--   Donors who gave with no earlier contact stay in the result, with 0 touches.
-- Limit: this covers people who gave. It does not show how many were contacted and never gave.

WITH first_gift AS (
    SELECT constituent_id, MIN(gift_date) AS gift_date
    FROM transactions
    WHERE type = 'gift'                      -- event registrations are not gifts
    GROUP BY constituent_id
),
touches AS (
    SELECT g.constituent_id,
           COALESCE(s.channel, 'no contact before gift') AS channel,
           COUNT(s.constituent_id) OVER (PARTITION BY g.constituent_id) AS touches_before_gift,
           ROW_NUMBER() OVER (
               PARTITION BY g.constituent_id
               ORDER BY s.sent_date DESC,
                        CASE WHEN s.channel = 'mail' THEN 0 ELSE 1 END,
                        s.channel) AS from_last
    FROM first_gift g
    LEFT JOIN solicitations s ON s.constituent_id = g.constituent_id
                             AND s.sent_date <= g.gift_date
)
SELECT channel                                  AS last_channel_before_gift,
       COUNT(*)                                 AS donors,
       ROUND(AVG(touches_before_gift * 1.0), 1) AS avg_touches_before_gift
FROM touches
WHERE from_last = 1
GROUP BY channel
ORDER BY donors DESC, channel;
