-- ISO-01 | Latest recorded exercise is within the internal calendar-day interval | Governance
SELECT id, CASE WHEN exercise IS NULL THEN 'Review' WHEN age_days<=test_interval_days THEN 'Pass' ELSE 'Fail' END,
       coalesce('Age ' || age_days || ' days / limit ' || test_interval_days, 'No exercise supplied'), refs
FROM latest_restore;

-- ISO-02 | Latest restore meets the service recovery time objective | Operation
SELECT id, CASE WHEN exercise IS NULL THEN 'Review' WHEN elapsed<=60*rto_min THEN 'Pass' ELSE 'Fail' END,
       coalesce('Restore ' || elapsed || ' seconds / limit ' || (60*rto_min),'No timing supplied'), refs
FROM latest_restore;

-- ISO-03 | Latest recovery point meets the service data loss objective | Operation
SELECT id, CASE WHEN exercise IS NULL THEN 'Review' WHEN loss<=60*rpo_min THEN 'Pass' ELSE 'Fail' END,
       coalesce('Data gap ' || loss || ' seconds / limit ' || (60*rpo_min),'No recovery point'), refs
FROM latest_restore;

-- ISO-04 | Latest restore has documented review | Governance
SELECT id, CASE WHEN reviewer IS NULL THEN 'Review' ELSE 'Pass' END,
       'Reviewer = ' || coalesce(reviewer,'unknown'), refs FROM latest_restore;

-- ISO-05 | Latest restore has verified integrity | Operation
SELECT id, CASE WHEN exercise IS NULL THEN 'Review' WHEN integrity='verified' THEN 'Pass' ELSE 'Fail' END,
       'Integrity = ' || coalesce(integrity,'unknown'), refs FROM latest_restore;
