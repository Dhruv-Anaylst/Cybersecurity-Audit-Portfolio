# 02 / AWS storage and audit logging

**Decision — prioritize the missing delivery assurance and archive recovery evidence.** Production account A02 has a configured multi-region trail, but the last qualifying delivery was 150 minutes old. An unrelated trail's recent delivery would have hidden the gap.

[12 decisions](WORKPAPERS.md) · [SQL](tests.sql) · [Source pack](inputs/) · [Delivery finding](../06-Risk-Register/REGISTER.md#aws-04)

## Test effective protection at the correct level

Two production accounts own five in-scope buckets. A03, B05 and T04 are development records retained to test the scope filter. The normalized account flags represent the effective account layer including any upstream restrictions known to the exercise. No access points are modeled.

For each setting, take the more restrictive value across the [account](inputs/accounts.csv) and [bucket](inputs/buckets.csv). Test the combined four positions individually. The order below is BlockPublicAcls, IgnorePublicAcls, BlockPublicPolicy and RestrictPublicBuckets.

| Bucket | Account flags | Bucket flags | Effective | Decision |
|---|---|---|---|---|
| B01 | 1111 | 0000 | 1111 | Account layer covers all positions |
| B03 | 1110 | 0001 | 1111 | Two layers jointly meet the baseline |
| B04 | 1110 | 1110 | 1110 | Final restriction missing at both layers |

A bucket-only check would flag B01 and B03 unnecessarily. B04's missing guardrail is a design exception. Effective access still depends on resource policies, ACLs and applicable access paths. Obtain those records before alleging public exposure.

## Reconcile control design with operation

| Trail | Configuration | Latest delivery UTC | Relevant to AWS-04? |
|---|---|---|---|
| T01 / A01 | Multi-region, management reads and writes | 23:55 | Yes, 5 minutes old |
| T02 / A02 | Multi-region, management reads and writes | 21:30 | Yes, 150 minutes old |
| T03 / A02 | Single region, writes only | 23:59 | Excluded from the full-coverage test |

The [query](tests.sql) restricts the population before selecting the latest timestamp. A maximum over all A02 deliveries yields one minute and a false pass. Check delivery health, applicable regions, source activity and destination records. An idle source is a competing explanation. No missing event count is inferred.

## Archive recovery

Of three critical buckets, B02 is the only one with suspended versioning. Previously stored versions may remain. The risk concerns subsequent writes. Request the suspension timeline, object retention settings and a documented restore of a synthetic object. Standard bucket B06 falls outside the critical-only rule.

**Technical references** · AWS documents [Block Public Access inheritance](https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-block-public-access.html) and [suspended versioning](https://docs.aws.amazon.com/AmazonS3/latest/userguide/VersionSuspendedBehavior.html). The 60-minute delivery threshold is local to this exercise.
