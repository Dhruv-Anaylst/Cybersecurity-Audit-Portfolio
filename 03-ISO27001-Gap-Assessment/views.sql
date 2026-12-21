-- Rank before testing. An older, faster recovery must never mask a newer miss.
CREATE VIEW latest_restore AS
WITH ranked AS (
 SELECT *, row_number() OVER (PARTITION BY service_id ORDER BY started_at DESC,id DESC) AS rn
 FROM restores
)
SELECT v.*, r.id AS exercise, r.reviewer, r.integrity,
       CAST(julianday(date(c.cut))-julianday(date(r.started_at)) AS INTEGER) AS age_days,
       unixepoch(r.ready_at)-unixepoch(r.started_at) AS elapsed,
       unixepoch(r.started_at)-unixepoch(r.recovery_point) AS loss,
       v.id || coalesce(' ' || r.id,'') AS refs
FROM services v CROSS JOIN engagement c
LEFT JOIN ranked r ON v.id=r.service_id AND r.rn=1;
