-- One approval per ticket and artifact is enforced in the input contract.
-- Keep non-matching approvals in the trail without duplicating the deployment.
CREATE VIEW releases AS
WITH history AS (
 SELECT ticket,group_concat(id,' ') AS approvals,group_concat(artifact,', ') AS approved_artifacts
 FROM (SELECT * FROM approvals ORDER BY id) GROUP BY ticket
)
SELECT d.*,a.approver,a.approved_at,h.approvals,h.approved_artifacts,
       unixepoch(a.approved_at)-unixepoch(d.deployed_at) AS lag_sec,
       d.id || coalesce(' ' || h.approvals,'') AS refs
FROM deployments d LEFT JOIN history h ON d.ticket=h.ticket
LEFT JOIN approvals a ON d.ticket=a.ticket AND d.artifact=a.artifact
WHERE d.environment='production';
