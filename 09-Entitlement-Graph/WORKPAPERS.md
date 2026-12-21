# Workpaper EG-01 / Effective access

Northline · Synthetic snapshot 2026-09-30 · [Method and limitations](README.md)

From 35 grant records, the traversal returned 19 paths and 18 distinct person / scope / function tuples.

Of 16 applicable comparisons, 10 have only one side present. The remaining combinations include 5 open, 0 pending further evidence and 1 monitored.

## Incompatible combinations

| Person | Unit | Rule | Result | Basis | Evidence |
|---|---|---|---|---|---|
| P11 | EU | SD01 | Open | No waiver | none |
| P13 | US | SD02 | Monitored | Current waiver with recorded review | W01 M01 |
| P14 | EU | SD03 | Open | Outside waiver period | W02 |
| P15 | EU | SD04 | Open | Scope mismatch | W03 |
| P16 | US | SD02 | Open | No authorized independent approval | W04 |
| P18 | US | SD03 | Open | Review older than seven days | W05 M05 |

## Sensitivity analysis

Each row independently omits grant records in memory at the original cutoff. Lost rights are distinct person / scope / function tuples. A scope change can affect several users.

| Omit | P11 EU release paths left | Rights lost | People affected | Lost rights |
|---|---:|---:|---:|---|
| E03 | 1 | 0 | 0 | none |
| E02 | 1 | 0 | 0 | none |
| E02 E03 | 0 | 1 | 1 | P11 EU F02 |
| E30 | 0 | 4 | 4 | P11 EU F02 / P12 US F02 / P15 EU F02 / P19 EU F02 |

## Source trails

Each sequence lists [grant IDs](inputs/grants.csv) from person to function. A slash separates independent paths.

### P11 / EU / SD01

**Treasury** · Separate payment creation from release

- Create payment · E01 E22 E29
- Release payment · E02 E24 E25 E23 E30 / E03 E30

### P13 / US / SD02

**Disputes** · Separate refund initiation from authorization

- Initiate refund · E06 E26 E31
- Authorize refund · E07 E32

### P14 / EU / SD03

**Controllership** · Separate journal posting from sign-off

- Post journal · E08 E27 E33
- Sign off journal · E09 E34

### P15 / EU / SD04

**Vendor management** · Separate beneficiary changes from payment release

- Edit beneficiary · E10 E28 E35
- Release payment · E11 E23 E30

### P16 / US / SD02

**Disputes** · Separate refund initiation from authorization

- Initiate refund · E12 E26 E31
- Authorize refund · E13 E32

### P18 / US / SD03

**Controllership** · Separate journal posting from sign-off

- Post journal · E16 E27 E33
- Sign off journal · E17 E34
