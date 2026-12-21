-- Counterfactual replay against a disposable database. Never rewrite original evidence.
-- Model prompt revocation, a recent complete delivery and a faster ledger exercise.
UPDATE decisions SET decision='deny' WHERE id='Q04';
UPDATE trails SET last_delivery='2026-06-30T23:50:00Z' WHERE id='T02';
UPDATE restores SET ready_at='2026-06-18T10:00:00Z' WHERE id='R03';

-- An independent review of the correct artifact is supplied. This makes two
-- previously unassessable tests conclusive as well as resolving the mismatch.
INSERT INTO approvals VALUES ('J13','C06','build06','P09','2026-05-11T15:55:00Z');
