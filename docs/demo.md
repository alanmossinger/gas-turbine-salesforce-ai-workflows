# Five-minute demo

A late part blocks an installation, its owner gets a task, and the dashboard shows it. Every project, order and date is
`SIMULATED`. The operators and generators in step 1 are public data.

**Each step was shown in the practice org** on 25 and 26 December 2026
([results](late_part_workflow.md#results-so-far)). The sequence below has not been run as one piece yet, so rehearse it once
before showing it.

## Before you start

- The setup, the 6 demo projects and their orders are in the org ([how](late_part_workflow.md#the-dashboard)).
- The connection runs as the limited integration user ([how](crm_setup.md#6-give-the-script-its-own-user)).
- You are logged in to Salesforce as the owner of the projects.
- Commands run in the project folder, with its Python environment switched on.

**Keep a copy of the simulated ERP and the message log.** The copies stay in `data/`, which Git ignores:

```powershell
Copy-Item data/interim/simulated_erp.db data/interim/simulated_erp_copy.db
```

```powershell
Copy-Item data/interim/message_log.parquet data/interim/message_log_copy.parquet
```

Use the copies only if a file is damaged and no newer message was sent. Salesforce refuses a message with an older version
number, so an old copy would no longer fit. The normal way back is under "Put everything back".

## Starting state

| | Before | Ready for the demo |
|---|---|---|
| Unit 1, target date | 1 August 2027 | 1 June 2027 |
| Unit 1, combustion liner set | 21 June 2027 | 10 May 2027 |
| Unit 1, readiness | Not assessed | **Ready** |
| Dashboard | 3 Not assessed, 1 At risk, 2 Blocked | 2 Not assessed, 1 At risk, 2 Blocked, 1 Ready |

1. Move the part back to 10 May and send the message:

   ```powershell
   python -m gtperf.simulators.erp move PO-1001 10 2027-05-10
   ```

   ```powershell
   python -m gtperf.integration.requirements_sync send
   ```

2. In Salesforce, open **DEMO-Example Unit 1 installation**. Set the target date to 1 June 2027, tick **Confirmed Ready**,
   and save. The readiness changes to **Ready**.

## The demo

| Minute | Do | Say |
|---|---|---|
| 1 | Open one public operator under **Accounts**, then one of its generators under **Assets** | "This is public data. I checked it, loaded it, and read it back." |
| 2 | Show the enterprise ID, then the System References of the generator | "Each system keeps its own number. This table says they mean the same turbine." |
| 3 | Open Unit 1. Show its customer, turbine, opportunity and parts. Then run the two commands below and refresh | "The ERP only says when the part arrives. Salesforce decides that the project is blocked." |
| 4 | In Setup, open **Flows**: Set Readiness, then Route Readiness Task. Then run the replay below | "One rule in one place. The same message again changes nothing." |
| 5 | Open the dashboard **Installation readiness (simulated data)** and click **Refresh** | "What is blocked, by how long, and who has a task." |

**Minute 3: the part is late.**

```powershell
python -m gtperf.simulators.erp move PO-1001 10 2027-06-21
```

```powershell
python -m gtperf.integration.requirements_sync send
```

**Minute 4: the same messages again.**

```powershell
python -m gtperf.integration.requirements_sync replay
```

## What should happen

| After | Unit 1 | Dashboard |
|---|---|---|
| The part is late | Blocked, 20 days late, Confirmed Ready is empty again, 1 open task | 3 Blocked, 1 At risk, 2 Not assessed; 3 late parts; 4 open tasks |
| The replay | No change. Every line says `already applied` | No change |

The replay trusts the project's own log. To ask Salesforce again without the log, run
`python -m gtperf.integration.live_checks messages`. It takes longer, and it updates the dates in
`reports/stage_02_checks.csv`.

## Put everything back

In Salesforce, set the target date of Unit 1 to **1 August 2027** and save. The part on 21 June is then in time, so the
project returns to **Not assessed**, the task closes, and the dashboard shows the starting numbers again. One more closed
task stays on the project.

## If something goes wrong

| What you see | What to do |
|---|---|
| `messages were set aside or are waiting` | Read the reason on the line above. Waiting messages are sent again by the next `send` |
| The project does not change | Refresh the page. Then check that the target date is 1 June 2027 |
| Login problems | Show [the picture of the dashboard](../reports/figures/salesforce_installation_readiness.png) and [the test results](late_part_workflow.md#results-so-far) |
