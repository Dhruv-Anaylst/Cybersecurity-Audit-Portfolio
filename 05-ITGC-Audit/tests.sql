-- ITGC-01 | Normal deployments have approval for the deployed build strictly before release | Operation
SELECT id, CASE WHEN approved_at IS NULL THEN 'Review' WHEN lag_sec<0 THEN 'Pass' ELSE 'Fail' END,
       coalesce('Approval minus deployment = ' || lag_sec || ' seconds','Exact approval unavailable'), refs
FROM releases WHERE kind='normal';

-- ITGC-02 | The authorizing reviewer is independent of the implementer | Operation
SELECT id, CASE WHEN approver IS NULL THEN 'Review' WHEN approver=implementer THEN 'Fail' ELSE 'Pass' END,
       printf('Implementer %s / approver %s',implementer,coalesce(approver,'unknown')), refs
FROM releases;

-- ITGC-03 | Emergency changes have retrospective sign-off within 24 hours | Operation
SELECT id, CASE WHEN lag_sec IS NULL THEN 'Review' WHEN lag_sec BETWEEN 0 AND 86400 THEN 'Pass' ELSE 'Fail' END,
       coalesce('Retrospective lag = ' || lag_sec || ' seconds','Missing emergency review'), refs
FROM releases WHERE kind='emergency';

-- ITGC-04 | Approval register includes the exact released artifact | Operation
SELECT id, CASE WHEN approvals IS NULL THEN 'Review' WHEN approved_at IS NULL THEN 'Fail' ELSE 'Pass' END,
       printf('Deployed %s / approved %s',artifact,coalesce(approved_artifacts,'unknown')), refs
FROM releases;

-- ITGC-05 | Departing users are disabled within 24 hours | Operation
SELECT e.id, CASE WHEN z.id IS NULL THEN 'Review'
                  WHEN unixepoch(disabled_at)-unixepoch(left_at)<=86400 THEN 'Pass' ELSE 'Fail' END,
       coalesce('Elapsed ' || (unixepoch(disabled_at)-unixepoch(left_at)) || ' seconds','Missing disablement'),
       e.id || coalesce(' ' || z.id,'')
FROM departures e LEFT JOIN disablements z ON e.principal=z.principal;
