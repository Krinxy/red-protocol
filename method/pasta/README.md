# method/pasta

PASTA (Process for Attack Simulation and Threat Analysis): the 7 stages. Each stage folder holds a `def.md` with a short definition and the project context, no reference lists.

[Back to `method/`](../README.md) | [Back to repository root](../../README.md)

## Contents

| Stage | Folder | Question |
|---|---|---|
| 1+2 | `01_02_define_objectives_and_technical_scope` | What is protected, and what is in play? |
| 3+4 | `03_04_application_decomposition_and_threat_analysis` | How is it built, which threats are realistic? |
| 5 | `05_vulnerability_analysis` | Which vulnerabilities exist (CWE/CVSS)? |
| 6 | `06_attack_modeling` | How is each one exploited? |
| 7 | `07_risk_impact_analysis` | What is the business impact, what is the fix? |

## How it connects

Stage 6 is the attack library. `attack/` is the executable counterpart (how). `attack/findings/` and `attack/<mode>/{pre,post}/` hold the results, `mitigation/` the fixes.

## How to use and update

1. Describe a new attack category as `06_attack_modeling/<category>/def.md` first, then implement it in `attack/modules/`.
2. Keep each `def.md` short; no reference lists.
