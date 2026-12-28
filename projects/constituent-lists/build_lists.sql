-- Put each constituent on one campaign list at most.
-- If two roles share a priority, the role name decides, so every run gives the same answer.
-- Example query written for this portfolio. Table and column names are not the university's.

WITH eligible AS (          -- remove anyone who must not be contacted
    SELECT id
    FROM constituents
    WHERE is_deceased = 0
      AND do_not_contact = 0
      AND NOT EXISTS (        -- opted out of this campaign
          SELECT 1 FROM opt_outs o
          WHERE o.id = constituents.id AND o.campaign = :campaign)
      AND NOT (unsubscribed = 1 AND :channel = 'email')
      AND NOT (record_type = 'individual' AND looks_like_company = 1)  -- hold for correction
      AND LENGTH(TRIM(COALESCE(salutation, ''))) > 1   -- hold blank or one-character values
      AND LENGTH(TRIM(COALESCE(addressee, ''))) > 1    -- LENGTH is LEN in SQL Server
),
ranked AS (                 -- a person can be an alumnus, a parent and a donor at once
    SELECT r.id, r.role,
           ROW_NUMBER() OVER (PARTITION BY r.id ORDER BY p.priority, p.role) AS choice
    FROM constituent_roles r
    JOIN eligible e          ON e.id = r.id
    JOIN campaign_priority p ON p.role = r.role
)
SELECT k.id,
       k.role AS list_name,
       CASE WHEN k.role = 'Alumni'     -- alumni: their own school first. Others: where they gave first
            THEN COALESCE(c.preferred_school, c.school_attended, c.last_gift_school, 'University-wide')
            ELSE COALESCE(c.preferred_school, c.last_gift_school, c.school_attended, 'University-wide')
       END AS first_designation
FROM ranked k
JOIN constituents c ON c.id = k.id
WHERE k.choice = 1
ORDER BY k.id;
