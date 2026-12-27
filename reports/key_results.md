# Key results: the full table

Each result has a label that says what kind of evidence it is. The
[README explains the labels](../README.md#3-key-implementation-results).

| Result | Value | Evidence | Date and scope | Source |
|---|---|---|---|---|
| Public records in Salesforce | **135** generators and **16** operators; every value matched when read back | `LIVE-PRACTICE-ORG` | 26 Dec 2026. Florida; operators are not customers | [Check](crm_check.csv) |
| Enterprise IDs | **195**, none empty or repeated | `LIVE-PRACTICE-ORG` | 25 Dec 2026. 151 public records and 44 samples that came with the org | [Log](stage_02_salesforce.md) |
| Links to EIA and EPA numbers | **177** added; a second run added 0 | `LIVE-PRACTICE-ORG` | 25 Dec 2026. Exact matches only | [Log](stage_02_salesforce.md) |
| Loading the data again | **0** records added; a correction stayed | `LIVE-PRACTICE-ORG` | 25 Dec 2026. 135 generators, 1 corrected on purpose | [Checks](stage_02_checks.csv) |
| Data quality rules | **12 of 12** bad records refused; 5 of 5 correct ones accepted, then undone | `LIVE-PRACTICE-ORG` | 25 Dec 2026. Tried on purpose | [Checks](stage_02_checks.csv) |
| Late part workflow | **10** cases passed with **2** Salesforce Flows | `LIVE-PRACTICE-ORG`, `SIMULATED` orders | 25 and 26 Dec 2026. Late, repeated, old and unknown messages | [Cases](../docs/late_part_workflow.md#how-it-is-proven) |
| Broken connection | **1** case passed | `MOCK-TESTED` | 26 Dec 2026. Not tried in the org | [Cases](../docs/late_part_workflow.md#how-it-is-proven) |
| From the ERP's change to a blocked project | **0.8 s** median, 1.3 s slowest | `LIVE-PRACTICE-ORG`, `SIMULATED` orders | 26 Dec 2026. 20 repeats, once the integration has started; not a production speed | [Every repeat](late_part_timing.csv) |
| Dashboard | **6** projects, 2 blocked, 3 open tasks | `LIVE-PRACTICE-ORG`, `SIMULATED` projects | 26 Dec 2026 | [Workflow](../docs/late_part_workflow.md#the-dashboard) |
| Conflicts in public data | **84 of 206** generators; 71 held back | `PUBLIC-OBSERVED` | EPA 2023 and EIA 2024. Florida generators found in both | [Ledger](evidence_ledger.csv) |
