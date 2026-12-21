-- Drive the population from inventory, never from received files alone.
CREATE VIEW contexts AS
WITH required(context) AS (VALUES ('office'),('bastion'))
SELECT h.id || '/' || r.context AS unit, s.id AS observed, s.root_login,
       s.password,s.kbd_interactive,h.id || coalesce(' ' || s.id,'') AS refs
FROM hosts h CROSS JOIN required r
LEFT JOIN ssh s ON h.id=s.host AND s.context=r.context;
