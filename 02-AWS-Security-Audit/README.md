# AWS security review

**Simulated engagement · Training account LAB01, one S3 bucket and one trail**

The archive bucket lacks object versioning. Public access controls and trail recording meet the exercise baseline.

## Procedure

Match the bucket identifier across both snapshots. Compare versioning status with Enabled and inspect the trail event scope.

[Evidence and assessment](evidence.csv) · Synthetic observations supplied for this exercise.

| ID | Internal criterion | Observation | Result |
|---|---|---|---|
| AWS-01 | Enable all four S3 public access blocks | archive-lab flags = true / true / true / true | Pass |
| AWS-02 | Enable versioning for the archive | archive-lab versioning = Suspended | Fail |
| AWS-03 | Record multi-region management activity | trail-lab logging = true, multi-region = true, management events = all | Pass |

## Finding AWS-02 · Archive versioning suspended

Likelihood **2/5** × impact **4/5** = **8/25**. Infrequent updates reduce likelihood, but an accidental overwrite could remove a required archive record.

- **Owner** — Cloud owner
- **Action** — Enable versioning and document recovery procedures.
- **Closure test** — Confirm Enabled and demonstrate recovery of a previous synthetic object version in a test bucket.

## Limits and follow-up

The snapshot covers one archive. No restore was performed and public access flags alone do not establish effective permissions.

[Risk register](../06-Risk-Register/) · [Portfolio](../README.md)
