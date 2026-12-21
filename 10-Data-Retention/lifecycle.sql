-- Each case must account for all three systems regardless of event or snapshot coverage.
-- All calculations use integral UTC seconds. Opposing boundaries are intentional:
-- a purge at its deadline is timely, and a hold protects [start, release).
CREATE VIEW inventory AS
SELECT c.case_id, p.copy_name, c.record_class, p.rule_id,
       unixepoch(c.closed_at) + 86400 * p.days AS initial_due,
       e.event_id, e.outcome, e.at_time,
       CASE WHEN e.outcome='confirmed' THEN unixepoch(e.at_time) END AS purge,
       o.read_id, o.state, o.observed_at,
       unixepoch(a.cutoff) AS cut
FROM cases c JOIN policy p USING (record_class)
CROSS JOIN assessment a
LEFT JOIN events e USING (case_id, copy_name)
LEFT JOIN observations o USING (case_id, copy_name);

-- A later hold cannot reach back to an object with a prior confirmed purge.
CREATE VIEW intervals AS
SELECT i.case_id, i.copy_name, h.hold_id,
       unixepoch(h.started_at) AS lo,
       coalesce(unixepoch(h.released_at),i.cut) AS hi,
       h.released_at IS NULL AS active,
       i.purge IS NOT NULL AND i.purge < coalesce(unixepoch(h.released_at),i.cut) AS protected_purge
FROM inventory i JOIN holds h ON i.case_id=h.case_id
  AND h.copy_scope IN ('all', i.copy_name)
  AND (i.purge IS NULL OR unixepoch(h.started_at)<=i.purge);

-- Compare to all prior ends. LAG alone would split a long interval around nested ones.
CREATE VIEW merged AS
WITH ordered AS (
  SELECT *, max(hi) OVER (
    PARTITION BY case_id, copy_name ORDER BY lo, hi, hold_id
    ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING
  ) AS prior_end
  FROM intervals
), islands AS (
  SELECT *, sum(CASE WHEN prior_end IS NULL OR lo>prior_end THEN 1 ELSE 0 END)
    OVER (PARTITION BY case_id, copy_name ORDER BY lo, hi, hold_id
          ROWS UNBOUNDED PRECEDING) AS segment
  FROM ordered
)
SELECT case_id, copy_name, segment, min(lo) AS start_s, max(hi) AS end_s
FROM islands GROUP BY case_id, copy_name, segment;

-- Only intervals that interrupt an unexpired clock add time.
-- Among disjoint segments, start minus prior duration never decreases.
CREATE VIEW clock AS
WITH running AS (
  SELECT *, coalesce(sum(end_s-start_s) OVER (
    PARTITION BY case_id, copy_name ORDER BY segment
    ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING
  ),0) AS earlier
  FROM merged
), accumulated AS (
  SELECT i.case_id, i.copy_name,
         sum(CASE WHEN r.start_s-r.earlier < i.initial_due
                  THEN r.end_s-r.start_s ELSE 0 END) AS paused
  FROM inventory i LEFT JOIN running r USING (case_id, copy_name)
  GROUP BY i.case_id, i.copy_name
), provenance AS (
  SELECT case_id, copy_name, group_concat(hold_id,' ') AS hold_ids,
         max(active) AS hold_open, max(protected_purge) AS breach
  FROM (SELECT * FROM intervals ORDER BY hold_id) GROUP BY case_id, copy_name
)
SELECT i.*, a.paused, i.initial_due+a.paused AS due,
       p.hold_ids, coalesce(p.hold_open,0) AS hold_open, coalesce(p.breach,0) AS breach
FROM inventory i JOIN accumulated a USING (case_id, copy_name)
LEFT JOIN provenance p USING (case_id, copy_name);

-- Keep a single primary disposition per copy. Positive failures survive missing evidence.
CREATE VIEW findings AS
WITH decisions AS (
  SELECT *,
    CASE WHEN breach=1 THEN 'purge_during_hold'
         WHEN purge>due THEN 'late_purge'
         WHEN state='present' AND unixepoch(observed_at)>purge THEN 'present_after_purge'
         WHEN purge IS NULL AND state='present' AND unixepoch(observed_at)>due THEN 'overdue_present'
         WHEN read_id IS NULL THEN 'missing_read'
         WHEN unixepoch(observed_at)<>cut-1 THEN 'stale_read'
         WHEN purge IS NOT NULL AND unixepoch(observed_at)<=purge THEN 'read_not_after_purge'
         WHEN state='absent' AND purge IS NULL THEN 'unproven_absence'
         WHEN purge IS NOT NULL THEN 'verified_removal'
         WHEN hold_open=1 THEN 'preserve'
         ELSE 'within_window' END AS reason
  FROM clock
)
SELECT case_id, copy_name, rule_id,
       strftime('%Y-%m-%dT%H:%M:%SZ',initial_due,'unixepoch') AS initial_due_utc,
       paused AS paused_seconds,
       strftime('%Y-%m-%dT%H:%M:%SZ',due,'unixepoch') AS assessed_due_utc,
       coalesce(hold_ids,'') AS holds, hold_open,
       coalesce(event_id,'') AS event_id, coalesce(outcome,'') AS outcome,
       coalesce(read_id,'') AS read_id, coalesce(state,'') AS observed_state,
       CASE WHEN reason IN ('purge_during_hold','late_purge','present_after_purge','overdue_present') THEN 'Fail'
            WHEN reason='verified_removal' THEN 'Pass'
            WHEN reason='preserve' THEN 'Held'
            WHEN reason='within_window' THEN 'Pending'
            ELSE 'Review' END AS status, reason
FROM decisions;
