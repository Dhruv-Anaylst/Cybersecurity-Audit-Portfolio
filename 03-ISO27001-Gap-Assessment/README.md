# ISO 27001 gap assessment

**Simulated engagement · Training ISMS, one backup process**

The team records backups but has missed its scheduled recovery exercise.

## Procedure

Trace inventory entries to owners, compare the restore log age with the internal schedule and inspect the approval record.

[Evidence and assessment](evidence.csv) · Synthetic observations supplied for this exercise.

| ID | Internal criterion | Observation | Result |
|---|---|---|---|
| ISO-01 | A.5.9 inventory records must include owners | All 6 sampled assets have owners | Pass |
| ISO-02 | A.8.13 internal restore test interval at most 90 days | Latest successful restore test 121 days ago | Fail |
| ISO-03 | A.5.18 privileged access reviews require sign-off | Quarterly review listed, signature page missing | Review |

## Finding ISO-02 · Recovery testing overdue

Likelihood **3/5** × impact **5/5** = **15/25**. Changes since the last test may disrupt recovery. A failed restore could interrupt all operations dependent on the sampled service.

- **Owner** — Continuity lead
- **Action** — Run an isolated restore and schedule recurring exercises.
- **Closure test** — Inspect a dated test record within 90 days with a successful integrity check and owner sign-off.

## Limits and follow-up

Request the signed review. The 90-day interval is a fictional internal rule. The ISO/IEC 27001:2022 Annex A references are illustrative and this sample cannot establish certification readiness.

[Risk register](../06-Risk-Register/) · [Portfolio](../README.md)
