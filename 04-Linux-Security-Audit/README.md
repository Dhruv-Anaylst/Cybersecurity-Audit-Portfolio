# Linux security review

**Simulated engagement · Linux application host L01**

The effective SSH configuration permits direct root access with keys. The training policy requires named accounts.

## Procedure

Compare the effective SSH settings with each rule independently. The root setting restricts password use but still permits key-based login.

[Evidence and assessment](evidence.csv) · Synthetic observations supplied for this exercise.

| ID | Internal criterion | Observation | Result |
|---|---|---|---|
| LIN-01 | Direct SSH login as root must be disabled | PermitRootLogin = prohibit-password | Fail |
| LIN-02 | Disable SSH password authentication | PasswordAuthentication = no | Pass |
| LIN-03 | Enable host firewall | Firewall active, default incoming deny | Pass |

## Finding LIN-01 · Direct root login allowed

Likelihood **2/5** × impact **4/5** = **8/25**. Key possession limits exposure, but a shared root identity weakens accountability for system-wide changes.

- **Owner** — Linux administrator
- **Action** — Verify named administrative access and recovery options, then disable direct root login through change control.
- **Closure test** — Confirm PermitRootLogin is no for all in-scope contexts and named administration remains available.

## Limits and follow-up

Only the default connection context was supplied. Check conditional configuration and approved recovery access before implementation.

[Risk register](../06-Risk-Register/) · [Portfolio](../README.md)
