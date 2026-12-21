-- AC-01 | Active administrators use phishing-resistant MFA | Design
SELECT id, CASE WHEN mfa='phishing_resistant' THEN 'Pass' ELSE 'Fail' END,
       'MFA method = ' || mfa, id
FROM principals WHERE role='admin' AND state='active';

-- AC-02 | Active administrators have independent, current approval | Governance
SELECT id, CASE WHEN review_due < date(:cut) OR approved_by=owner THEN 'Fail'
                WHEN approved_by IS NULL THEN 'Review' ELSE 'Pass' END,
       printf('Owner %s / approver %s / due %s', owner, coalesce(approved_by,'unknown'), review_due), id
FROM principals WHERE role='admin' AND state='active';

-- AC-03 | Privileged sessions have a maximum lifetime of 900 seconds | Design
SELECT s.id,
       CASE WHEN unixepoch(expires_at)-unixepoch(issued_at) <= 900 THEN 'Pass' ELSE 'Fail' END,
       printf('Lifetime %d seconds',unixepoch(expires_at)-unixepoch(issued_at)),
       s.id || ' ' || p.id
FROM sessions s JOIN principals p ON p.id=s.principal WHERE p.role='admin';

-- AC-04 | No allowed request at or after expiration | Operation
SELECT d.id, CASE WHEN decision='allow' AND d.at >= s.expires_at THEN 'Fail' ELSE 'Pass' END,
       printf('%s / %+d seconds relative to expiry', decision, unixepoch(d.at)-unixepoch(s.expires_at)),
       d.id || ' ' || s.id || ' ' || s.principal
FROM decisions d JOIN sessions s ON d.session=s.id;

-- AC-05 | Deny requests from the instant of revocation | Operation
SELECT d.id, CASE WHEN decision='deny' THEN 'Pass' ELSE 'Fail' END,
       printf('%s / %d seconds after revocation', decision, unixepoch(d.at)-unixepoch(s.revoked_at)),
       d.id || ' ' || s.id || ' ' || s.principal
FROM decisions d JOIN sessions s ON d.session=s.id
WHERE s.revoked_at IS NOT NULL AND d.at >= s.revoked_at;
