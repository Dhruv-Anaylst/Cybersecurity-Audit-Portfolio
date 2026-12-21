# 05 / IT general controls · Release integrity and offboarding

**Decision — escalate D06 for independent reconciliation.** The deployment register lists build06. The decision for that ticket authorizes build06-old. Counting a matching ticket as approval would obscure the discrepancy.

[35 decisions](WORKPAPERS.md) · [Release view](views.sql) · [SQL](tests.sql) · [Source pack](inputs/) · [D06 treatment](../06-Risk-Register/REGISTER.md#itgc-04)

## Establish the population

Start with twelve deployment events. Exclude D11, a staging event. The remaining eleven production releases comprise nine normal and two emergency changes. Eleven release IDs, twelve approval rows and two departures represent different populations. Approval records represent final decisions per ticket and build. There are no rescissions in this model.

| Reconciliation strategy | Result | Consequence |
|---|---:|---|
| Production deployments | 11 rows | Intended grain is one release |
| Inner join on ticket alone | 12 rows | D10 duplicates while D06 appears approved |
| Inner join on ticket and artifact | 10 rows | D06 silently disappears |
| Left join on ticket and artifact, preserve ticket history | 11 rows | D06 remains assessable and D10 counts once |

The [release view](views.sql) aggregates ticket history separately. A unique key on ticket plus artifact prevents duplicate final decisions from inflating the population. In a real pipeline, obtain immutable artifact digests and signed provenance. The sample build labels are stand-ins.

## Reperform the exceptions

| Release | Decision | Reason and follow-up |
|---|---|---|
| D02 | Timing fails | J02 was recorded 1,500 seconds after the normal release. Obtain the deployment gate log. |
| D03 | Independence fails | P03 approved and implemented the change. Check for any separately evidenced reviewer. |
| D06 | Artifact fails, timing and independence need review | J06 identifies the wrong build. Request the correct artifact history once under PBC-04. |
| D08 | Emergency review fails | J08 was 26 hours after deployment. D04 meets the inclusive 24-hour deadline exactly. |
| D10 | Pass | J10 matches the deployed artifact. J11 belongs to a different build on the same ticket. |

Four distinct production releases have confirmed exceptions. D06's two unresolved questions refer to the same release. Treating each unanswered question as another affected release would overstate the issue.

## Leaver reconciliation

Join HR departures to disablement events by principal. U05 was disabled after two hours and U06 after exactly 24 hours. Both meet the inclusive limit for the supplied identity system. Confirm other access paths, outstanding sessions and completeness of the HR population before extending this conclusion.

## Reproduce D06

~~~sh
python 07-Audit-Automation/audit.py --trace ITGC-04 D06
python 07-Audit-Automation/audit.py --scenario
~~~

The replay introduces a hypothetical independent decision five minutes before deployment for the correct artifact. Three results change. Only one of the three was a confirmed failure. Historical closure would require trustworthy contemporaneous evidence and subsequent operating tests.
