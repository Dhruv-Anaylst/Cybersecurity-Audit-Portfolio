-- AWS-01 | All four public access blocks apply to each production bucket | Design
WITH flags AS (
 SELECT b.id,a.id AS parent,
        max(a.block_acls,b.block_acls) AS f1, max(a.ignore_acls,b.ignore_acls) AS f2,
        max(a.block_policy,b.block_policy) AS f3, max(a.restrict_buckets,b.restrict_buckets) AS f4
 FROM buckets b JOIN accounts a ON b.account=a.id WHERE a.environment='production'
)
SELECT id, CASE WHEN f1+f2+f3+f4=4 THEN 'Pass' ELSE 'Fail' END,
       printf('Effective flags %d / %d / %d / %d',f1,f2,f3,f4), id || ' ' || parent FROM flags;

-- AWS-02 | Critical production buckets have versioning enabled | Design
SELECT b.id, CASE WHEN versioning='Enabled' THEN 'Pass' ELSE 'Fail' END,
       'Versioning = ' || versioning, b.id || ' ' || a.id
FROM buckets b JOIN accounts a ON b.account=a.id
WHERE a.environment='production' AND b.tier='critical';

-- AWS-03 | Each production account has a logging multi-region trail with management reads and writes | Design
SELECT a.id, CASE WHEN count(t.id)=0 THEN 'Review'
                  WHEN max(logging*multi_region*management_reads*management_writes)=1 THEN 'Pass'
                  ELSE 'Fail' END,
       printf('%d qualifying trails of %d',sum(logging*multi_region*management_reads*management_writes),count(t.id)),
       a.id || coalesce(' ' || group_concat(t.id,' '),'')
FROM accounts a LEFT JOIN trails t ON t.account=a.id
WHERE a.environment='production' GROUP BY a.id;

-- AWS-04 | At least one qualifying trail delivered within the last 60 minutes | Operation
WITH scope AS (
 SELECT a.id,t.id AS trail,last_delivery FROM accounts a LEFT JOIN trails t
 ON t.account=a.id AND t.logging*t.multi_region*t.management_reads*t.management_writes=1
 WHERE a.environment='production'
)
SELECT id, CASE WHEN max(last_delivery) IS NULL THEN 'Review'
       WHEN unixepoch(:cut)-unixepoch(max(last_delivery))<=3600 THEN 'Pass' ELSE 'Fail' END,
       'Latest qualifying delivery = ' || coalesce(max(last_delivery),'unknown'),
       id || coalesce(' ' || group_concat(trail,' '),'')
FROM scope GROUP BY id;
