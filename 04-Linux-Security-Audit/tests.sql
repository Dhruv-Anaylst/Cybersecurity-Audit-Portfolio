-- LIN-01 | Direct root login is disabled in every required SSH context | Design
SELECT unit, CASE WHEN observed IS NULL THEN 'Review' WHEN root_login='no' THEN 'Pass' ELSE 'Fail' END,
       'PermitRootLogin = ' || coalesce(root_login,'unknown'), refs FROM contexts;

-- LIN-02 | Password and keyboard-interactive methods are disabled in each context | Design
SELECT unit, CASE WHEN observed IS NULL THEN 'Review'
                  WHEN password='no' AND kbd_interactive='no' THEN 'Pass' ELSE 'Fail' END,
       coalesce('Password = ' || password || ' / interactive = ' || kbd_interactive,'No configuration'), refs
FROM contexts;

-- LIN-03 | Host audit service is active | Design
SELECT h.id, CASE WHEN t.id IS NULL THEN 'Review' WHEN audit_active=1 THEN 'Pass' ELSE 'Fail' END,
       'Agent active = ' || coalesce(audit_active,'unknown'), h.id || coalesce(' ' || t.id,'')
FROM hosts h LEFT JOIN telemetry t ON h.id=t.host;

-- LIN-04 | Collector received a host heartbeat within 15 minutes | Operation
SELECT h.id, CASE WHEN t.last_receipt IS NULL THEN 'Review'
                  WHEN unixepoch(:cut)-unixepoch(last_receipt)<=900 THEN 'Pass' ELSE 'Fail' END,
       'Last receipt = ' || coalesce(last_receipt,'unknown'), h.id || coalesce(' ' || t.id,'')
FROM hosts h LEFT JOIN telemetry t ON h.id=t.host;
