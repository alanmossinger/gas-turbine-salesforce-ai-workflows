# Do planned gas turbines start on time?

Source: EIA-860M, the monthly U.S. generator list, 2020-12 to 2026-11 (72 files). Evidence label: PUBLIC-OBSERVED.

## Answer

**17% of planned gas turbines were running by the first planned month, and 62% a year after it.** With 95% confidence the shares are between 7% and 27%, and between 49% and 73%.

![Share of turbines running after the first planned date, by construction stage](figures/stage1_planned_start_dates.png)

| Turbines | Number | Plants | On the first date | 3 months later | 6 months later | 12 months later |
|---|---|---|---|---|---|---|
| All | 214 | 89 | 17% | 41% | 55% | 62% |
| Under construction when first listed | 87 | 36 | 25% | 62% | 80% | 89% |
| Construction not started | 127 | 56 | 11% | 26% | 38% | 44% |

The table covers 214 turbines whose first planned date was at least 12 months before the last file. Of these, 151 started, 49 were canceled or postponed, 10 are still planned, and 4 left the list without a known outcome. Every one that did not start counts as not running.

**What under construction means:** the generating unit is being built at the plant, as its owner reports to EIA. It is not the turbine being made in a factory, and EIA does not say if the turbine was ordered or delivered. Each unit has its own status, so one plant can have units in both groups. Of the 87 units in this group, 10 had finished construction but were not yet in commercial operation.

What had happened to them by November 2026:

| What happened | Construction not started | Under construction |
|---|---|---|
| Running within a year of the planned date | 56 (44%) | 77 (89%) |
| Running, but more than a year late | 16 (13%) | 2 (2%) |
| Canceled or postponed | 44 (35%) | 5 (6%) |
| Still planned | 7 (6%) | 3 (3%) |
| Left the list, outcome unknown | 4 (3%) | 0 (0%) |
| **Total** | **127** | **87** |

Shares are rounded, so they may not add up to exactly 100%. EIA puts canceled and postponed projects on one list, so some may still come back. The 44 canceled or postponed turbines whose construction had not started are at 18 plants, so a few project decisions can move this share.

**What it means for planning:** look at the stage, not only the date. A turbine under construction usually comes months late. Of the turbines whose construction had not started, 35% were canceled or postponed.

Part of the gap comes from time: early projects also have dates further away. Among turbines planned more than 12 months ahead, 67% of those under construction ran a year after the date, against 36% of the others. The groups are then small, so read this as a direction.

## How dates move

From one month to the next, 6.4% of the dates moved later and 0.6% moved earlier. A typical move later is 2 months.

## The list today

| November | Planned turbines | Plants | Capacity (GW) |
|---|---|---|---|
| 2021 | 97 | 48 | 24.4 |
| 2022 | 69 | 38 | 17.7 |
| 2023 | 59 | 33 | 12.9 |
| 2024 | 99 | 46 | 21.6 |
| 2025 | 166 | 68 | 32.1 |
| 2026 | 391 | 95 | 54.5 |

One plant, Project Matador Gas Plant (PMG), has 118 of the 391 turbines. So count plants or capacity, not only turbines.

## Limits

- EIA does not say why a date moved. Permits, money, parts and grid connections all look the same here. This is the owner's plan, not a manufacturer's delivery or installation schedule.
- For turbines already on the first list, the first date is the plan in December 2020. It may have moved before.
- Turbines at one plant move together. The ranges above allow for that.
- 43 of the 219 turbines that started after 2020-12 were never on a planned list. Nothing is known about their plans.
- Two turbines changed plant number before they started. They were linked by hand; see `MOVED_GENERATORS` in `config.py`.
- Only generators at sites of 1 MW or more are listed. Steam turbines of combined cycle plants are left out.

## Reproduce

```
python -m gtperf.eia860m
python -m gtperf.planned
python -m gtperf.schedule
python -m gtperf.schedule_report
```
