-- Each independent source supplies a signed movement. Refund amounts on the
-- platform arrive unsigned. Preserve ledger duplicates before joining.
CREATE TEMP VIEW scoped AS
WITH all_entries AS (
    SELECT 'platform' AS src, id, merchant, batch, movement, currency,
           CASE kind WHEN 'refund' THEN -amount_minor ELSE amount_minor END AS amount,
           at, due FROM platform
    UNION ALL
    SELECT 'processor', id, merchant, batch, movement, currency, net_minor, at, NULL FROM processor
    UNION ALL
    SELECT 'ledger', id, merchant, batch, movement, currency, posted_minor, at, NULL FROM ledger
)
SELECT e.*
FROM all_entries e CROSS JOIN settings s
WHERE e.merchant IN ('US01','EU01') AND e.batch = s.batch_id AND e.at < s.cutoff;

-- Reuse the reporting population for both refunds and their parent captures.
CREATE TEMP VIEW invalid_refunds AS
WITH in_scope AS (
    SELECT p.* FROM platform p JOIN scoped s ON s.src='platform' AND s.id=p.id
)
SELECT r.merchant,r.batch,r.parent FROM in_scope r LEFT JOIN in_scope c
ON c.merchant=r.merchant AND c.batch=r.batch AND c.movement=r.parent
AND c.kind='capture' AND c.currency=r.currency AND c.at < r.at
WHERE r.kind='refund'
GROUP BY r.merchant,r.batch,r.parent
HAVING count(c.id)<>count(*) OR sum(r.amount_minor)>max(c.amount_minor);

-- Conditional aggregation keeps unmatched keys from every source.
-- Never group by currency here. A currency discrepancy belongs to one movement.
CREATE TEMP VIEW compared AS
SELECT merchant, movement, group_concat(id,' ') AS records,
       count(*) FILTER (WHERE src='platform') AS n_platform,
       count(*) FILTER (WHERE src='processor') AS n_processor,
       count(*) FILTER (WHERE src='ledger') AS n_ledger,
       count(DISTINCT currency) AS denominations,
       max(currency) FILTER (WHERE src='platform') AS platform_ccy,
       max(currency) FILTER (WHERE src='processor') AS processor_ccy,
       CASE WHEN count(DISTINCT currency) FILTER (WHERE src='ledger') > 1 THEN 'MIXED'
            ELSE max(currency) FILTER (WHERE src='ledger') END AS ledger_ccy,
       max(amount) FILTER (WHERE src='platform') AS platform_minor,
       max(amount) FILTER (WHERE src='processor') AS processor_minor,
       CASE WHEN count(DISTINCT currency) FILTER (WHERE src='ledger') = 1
            THEN sum(amount) FILTER (WHERE src='ledger') END AS ledger_minor,
       max(at) FILTER (WHERE src='platform') AS platform_at,
       max(at) FILTER (WHERE src='processor') AS processor_at,
       min(at) FILTER (WHERE src='ledger') AS first_post,
       max(at) FILTER (WHERE src='ledger') AS last_post, max(due) AS due
FROM (SELECT * FROM scoped ORDER BY id)
GROUP BY merchant, movement;

CREATE TEMP VIEW verdicts AS
SELECT merchant, movement, records,
       CASE WHEN n_platform=0 THEN 'Unlinked downstream'
            WHEN n_processor=0 THEN 'Missing processor'
            WHEN denominations<>1 THEN 'Currency mismatch'
            WHEN processor_at<platform_at OR first_post<processor_at THEN 'Sequence exception'
            WHEN n_ledger>1 THEN 'Duplicate posting'
            WHEN platform_minor<>processor_minor THEN 'Processor variance'
            WHEN n_ledger=0 AND due >= cutoff THEN 'Pending'
            WHEN n_ledger=0 THEN 'Missing posting'
            WHEN ledger_minor<>processor_minor THEN 'Ledger variance'
            WHEN last_post>due THEN 'Late posting'
            ELSE 'Matched' END AS decision,
       platform_ccy, processor_ccy, ledger_ccy, platform_minor, processor_minor, ledger_minor,
       CASE WHEN denominations=1 AND n_platform=1 THEN coalesce(ledger_minor,0)-platform_minor END
           AS ledger_less_platform_minor,
       n_platform,n_processor,n_ledger,due,platform_at,processor_at,first_post,last_post
FROM compared CROSS JOIN settings;

-- Independent totals remain in native currency, even for mismatched movements.
CREATE TEMP VIEW totals AS
SELECT currency,
       sum(CASE WHEN src='platform' THEN amount ELSE 0 END) AS platform_minor,
       sum(CASE WHEN src='processor' THEN amount ELSE 0 END) AS processor_minor,
       sum(CASE WHEN src='ledger' THEN amount ELSE 0 END) AS ledger_minor,
       count(*) FILTER (WHERE src='platform') AS platform_rows,
       count(*) FILTER (WHERE src='processor') AS processor_rows,
       count(*) FILTER (WHERE src='ledger') AS ledger_rows
FROM scoped GROUP BY currency;
