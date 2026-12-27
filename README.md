# Gas Turbine Salesforce AI Workflows

### Enterprise Master Data, Process Automation and AI for Gas Services

[![Checks](https://github.com/alanmossinger/gas-turbine-salesforce-ai-workflows/actions/workflows/checks.yml/badge.svg)](https://github.com/alanmossinger/gas-turbine-salesforce-ai-workflows/actions/workflows/checks.yml)

**[Results](#3-key-implementation-results)** · **[Architecture](#4-enterprise-architecture)** ·
**[Demo](#5-working-salesforce-application)** · **[AI](#6-ai-and-responsible-automation)** ·
**[Roadmap](#7-implementation-roadmap)** · **[Technical documentation](#8-technical-documentation-and-evidence)**

## 1. Executive summary

One late part can delay a gas turbine installation, above all when nobody is told to act. And nobody can act well on data
that they do not trust. This project works on both: trusted master data in Salesforce, and workflows that turn a problem
into a task.

It is an independent, AI-assisted portfolio proof of concept. It uses public U.S. energy data, a free Salesforce
practice org and a simulated ERP. **Three capabilities work today:**

| Capability | What it does |
|---|---|
| **Salesforce as the master** | Each customer, turbine and project has one enterprise ID. The script can add records, but not overwrite a correction |
| **A late part becomes an action** | The ERP reports a new date. Salesforce blocks the project, gives its owner one task and updates a dashboard |
| **AI proposes, a person decides** | An AI agent researches conflicts between two public sources. It cannot approve an answer or change a record |

Each step was designed, approved, tested and written down, with more than 300 automated tests, 7
[decision records](docs/decisions) and [the known problems](docs/current_state.md#known-problems).

![Salesforce dashboard with simulated data: 2 of 6 installations are blocked, by 26 and 5 days, and 3 tasks are open](reports/figures/salesforce_installation_readiness.png)

*The dashboard in the practice org, 26 December 2026. Its projects, orders and dates are simulated records.
[What it shows](#the-dashboard-for-managers).*

## 2. Business problems addressed

These are common problems in industrial service, not facts about one company.

| Problem | Solution | Works today with |
|---|---|---|
| Each system has its own customer, equipment and project numbers | One Salesforce record with an enterprise ID, linked to each system's own number | Public operators and generators, and invented projects |
| Sources disagree about the same machine | Checks and rules, then AI research, then a person decides | Public data; 55 of 89 conflicts are not researched yet |
| The project team hears too late about a late part | The ERP sends the date, Salesforce decides, and the owner gets one task | A simulated ERP |
| The backlog is collected by hand | A dashboard with blocked projects, late parts and open tasks | 6 invented projects |

**The business value is not measured yet.** A pilot with real systems should compare installations finished on
schedule, age of the backlog, work finished per month, coordination hours, complete records and duplicates.

## 3. Key implementation results

Each result has a label that says what kind of evidence it is:

- `PUBLIC-OBSERVED`: real public data, or a result computed from it
- `LIVE-PRACTICE-ORG`: really done in the free Salesforce practice org
- `SIMULATED`: invented business records
- `MOCK-TESTED`: tested against a stand-in, not the real system
- `PLANNED`: proposed, not built

| Result | Value | Evidence | Date and scope | Source |
|---|---|---|---|---|
| Public records in Salesforce | **135** generators and **16** operators; every value matched when read back | `LIVE-PRACTICE-ORG` | 26 Dec 2026. Florida; operators are not customers | [Check](reports/crm_check.csv) |
| Enterprise IDs | **195**, none empty or repeated | `LIVE-PRACTICE-ORG` | 25 Dec 2026. 151 public records and 44 samples that came with the org | [Log](reports/stage_02_salesforce.md) |
| Links to EIA and EPA numbers | **177** added; a second run added 0 | `LIVE-PRACTICE-ORG` | 25 Dec 2026. Exact matches only | [Log](reports/stage_02_salesforce.md) |
| Loading the data again | **0** records added; a correction stayed | `LIVE-PRACTICE-ORG` | 25 Dec 2026. 135 generators, 1 corrected on purpose | [Checks](reports/stage_02_checks.csv) |
| Data quality rules | **12 of 12** bad records refused; 5 of 5 correct ones accepted, then undone | `LIVE-PRACTICE-ORG` | 25 Dec 2026. Tried on purpose | [Checks](reports/stage_02_checks.csv) |
| Late part workflow | **10** cases passed with **2** Salesforce Flows | `LIVE-PRACTICE-ORG`, `SIMULATED` orders | 25 and 26 Dec 2026. Late, repeated, old and unknown messages | [Cases](docs/late_part_workflow.md#how-it-is-proven) |
| Broken connection | **1** case passed | `MOCK-TESTED` | 26 Dec 2026. Not tried in the org | [Cases](docs/late_part_workflow.md#how-it-is-proven) |
| From the ERP's change to a blocked project | **0.8 s** median, 1.3 s slowest | `LIVE-PRACTICE-ORG`, `SIMULATED` orders | 26 Dec 2026. 20 repeats, once the integration has started; not a production speed | [Every repeat](reports/late_part_timing.csv) |
| Dashboard | **6** projects, 2 blocked, 3 open tasks | `LIVE-PRACTICE-ORG`, `SIMULATED` projects | 26 Dec 2026 | [Workflow](docs/late_part_workflow.md#the-dashboard) |
| Conflicts in public data | **84 of 206** generators; 71 held back | `PUBLIC-OBSERVED` | EPA 2023 and EIA 2024. Florida generators found in both | [Ledger](reports/evidence_ledger.csv) |

### Why dates matter: look at the construction stage

![Line chart: a year after the first planned date, 89% of gas turbines already under construction are running, against 44% of those where construction had not started](reports/figures/stage1_planned_start_dates.png)

`PUBLIC-OBSERVED`. 72 monthly EIA lists, up to November 2026, show what happened to 214 planned U.S. gas turbines. Only
**17% were running by their first planned date, and 62% a year later.** The construction stage separates two cases.

**What "under construction" means:** the generating unit is being built at the plant, as its owner reports to EIA. It is
not the turbine being made in a factory, and EIA does not say if the turbine was ordered or delivered. Of the 87 units in
this group, 10 had finished construction but were not yet in commercial operation.

**How to read the chart**

- **Left side, who was on time:** 25% of the turbines under construction (22 of 87) were running by the first planned
  date, against 11% of those not started (14 of 127). Both are low: even with construction under way, 3 out of 4 missed
  the date.
- **Right side, who was running a year later:** most turbines under construction had caught up (89%), but fewer than half
  of the others had (44%).

Construction under way does not mean on time, but it usually means that the turbine gets built. A likely reason is that
fewer steps are left that can go wrong, such as permits, financing or ordering equipment. That is an interpretation, not
something the data shows.

| Stage when first listed | On the planned date | A year later | What it means for planning |
|---|---|---|---|
| **Already under construction** (87) | 25% | **89%** | Usually late, but it usually gets built. Allow for some months of delay |
| **Construction not started** (127) | 11% | **44%** | The project itself is uncertain: 35% were canceled or postponed. Commit parts and crews with care |

What had happened to these turbines, from across the U.S., by November 2026:

| What happened | Construction not started | Under construction |
|---|---|---|
| Running within a year of the planned date | 56 (44%) | 77 (89%) |
| Running, but more than a year late | 16 (13%) | 2 (2%) |
| Canceled or postponed | 44 (35%) | 5 (6%) |
| Still planned | 7 (6%) | 3 (3%) |
| Left the list, outcome unknown | 4 (3%) | 0 (0%) |
| **Total** | **127** | **87** |

EIA lists canceled and postponed projects together, so some may still come back. Shares are rounded.

**In short: plan parts and crews by the construction stage, not only by the date.** The stage is a signal, not proof of
the cause: projects that had not started also tended to have dates further away. The dates are the owner's plan, not a
manufacturer's delivery date, and EIA does not say why a date moved.
[Full report and limits](reports/planned_projects.md).

## 4. Enterprise architecture

One diagram shows a proposed target. The other three show what is built.

**Colors:** gray is a source or ordinary code, blue is Salesforce, orange is AI, green is a person or a result. **A dashed
line means proposed.**

### A. Enterprise architecture: the proposed target

```mermaid
flowchart TB
  accTitle: Enterprise architecture, proposed target
  accDescr: SAP, OnePM, a global event calendar and finance would connect through an integration layer to Salesforce, which holds the shared master data. Only the simulated ERP is connected today. Salesforce feeds Flows, AI agents and dashboards.
  SAP["<b>SAP</b><br/>materials, orders, costs<br/>(proposed)"]
  PM["<b>OnePM</b><br/>project execution<br/>(proposed)"]
  CAL["<b>Global Event Calendar</b><br/>resources<br/>(proposed)"]
  FIN["<b>Finance</b><br/>financial performance<br/>(proposed)"]
  ERP["<b>Simulated ERP</b><br/>arrival dates of parts<br/>(implemented)"]
  INT["<b>Integration</b><br/>checks, ID mapping, safe retries"]
  SF["<b>Salesforce: enterprise master data</b><br/>customers, installed base,<br/>opportunities, projects<br/>enterprise IDs, ownership, quality"]
  AUTO["<b>Salesforce Flow</b><br/>known rules"]
  AI["<b>Python AI agents</b><br/>research and recommend"]
  BI["<b>Reports and dashboards</b><br/>monitor and decide"]
  VAL["<b>Target business value</b><br/>better execution, visibility, fewer delays"]
  SAP <-.-> INT
  PM <-.-> INT
  CAL <-.-> INT
  FIN <-.-> INT
  ERP --> INT
  INT --> SF
  SF --> AUTO
  SF -.-> AI
  SF --> BI
  AUTO -.-> VAL
  AI -.-> VAL
  BI -.-> VAL
  classDef proposed fill:#f9fafb,stroke:#6b7280,stroke-dasharray:5 5,color:#111827
  classDef code fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef salesforce fill:#dbeafe,stroke:#1d4ed8,color:#111827
  classDef ai fill:#ffedd5,stroke:#c2410c,color:#111827
  class SAP,PM,CAL,FIN,VAL proposed
  class ERP,INT code
  class SF,AUTO,BI salesforce
  class AI ai
```

*No real SAP, OnePM, calendar or finance system is connected. The AI agent exists, but it researches public data; its
link to Salesforce data is proposed. [Image](docs/images/architecture_a_target.png).*

Salesforce holds the shared identity of each customer, turbine, opportunity and project. Orders, costs and detailed
schedules stay in the systems that own them.

### B. Master data management: implemented in the practice org

```mermaid
flowchart TB
  accTitle: Master data management, implemented in the practice org
  accDescr: Public EIA and EPA data is checked and compared. Records that agree go to Salesforce as new records. Conflicts go through rules, an AI agent and a person. Unresolved ones are held back. Existing Salesforce values are never overwritten.
  SOURCES["Public EIA and EPA data"] --> CHECK["Check and compare"]
  CHECK -->|"agree and complete"| READY["Settled new records"]
  CHECK -->|"conflict or missing value"| REVIEW["Rules and AI agent propose,<br/>a data steward decides"]
  REVIEW -->|"approved"| READY
  REVIEW -->|"unresolved"| HOLD["Held back"]
  READY -->|"add only, never overwrite"| SF["<b>Salesforce master data</b>"]
  SF --> IDS["Enterprise ID, linked to<br/>each system's own ID"]
  SF -->|"public value differs later"| PROPOSAL["Difference is reported,<br/>the steward decides"]
  classDef code fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef salesforce fill:#dbeafe,stroke:#1d4ed8,color:#111827
  classDef person fill:#dcfce7,stroke:#15803d,color:#111827
  class SOURCES,CHECK,READY,HOLD code
  class SF,IDS salesforce
  class REVIEW,PROPOSAL person
```

*The decision is made on a review page outside Salesforce. Approval inside Salesforce is planned.
[Image](docs/images/architecture_b_master_data.png).*

| ID | Example | Issued by | Used for |
|---|---|---|---|
| Record ID | 18 letters and digits | Salesforce, different in every org | Links inside one org |
| Source ID | `612-CT1` | EIA, EPA, the ERP and others | Finding the record that a system means |
| Enterprise ID | `AST-000017` | Salesforce, once | The one name shared by all systems |

**One example with real public data:**

<img src="docs/images/example_enterprise_ids.png" width="640" alt="Card for Florida Power & Light Co: enterprise customer ID CUST-000020, EIA operator ID 6452, 66 generators in Salesforce, data owner: data steward. One generator, Fort Myers 612-CT1, has enterprise ID AST-000017, EIA number 612-CT1 and EPA number 612-PFM3A">

*A drawing of values read from the practice org on 26 December 2026, not a Salesforce screen.
[The real screens](#one-generator-one-enterprise-id).*

- **The same generator has two outside numbers.** EIA calls it `612-CT1`, and EPA calls it `612-PFM3A`.
- **Salesforce gives it one shared ID,** `AST-000017`, and remembers both numbers.
- **In a company,** its SAP and OnePM numbers would be linked in the same way (`PLANNED`).
- **The card has no sale or installation,** because real ones are not public. Those in this project are invented.

The data steward owns the name, capacity and start year. The load fills them in once and cannot change them.
[Who owns each field](docs/salesforce_master.md#who-owns-each-field).

### C. Installation readiness: implemented with a simulated ERP

```mermaid
flowchart TB
  accTitle: Installation readiness, implemented with a simulated ERP
  accDescr: The simulated ERP sends a late date. The Python integration checks it and updates a Project Requirement in Salesforce. The first Flow sets the readiness. The second Flow opens or closes one task. The dashboard shows the result.
  ERP["Simulated ERP:<br/>a part arrives later"] --> API["Python integration:<br/>check, map, replay safely"]
  API --> REQ["Project Requirement:<br/>new arrival date"]
  REQ --> FLOW["<b>Flow 1: set the readiness</b>"]
  FLOW -->|"blocked or at risk"| TASK["Flow 2: one open task<br/>for the project's owner"]
  FLOW -->|"no longer blocked or at risk"| CLOSE["Flow 2: close the task"]
  CLOSE --> CONFIRM["A person confirms<br/>that it is ready"]
  FLOW --> DASH["Dashboard: readiness,<br/>late parts, open tasks"]
  classDef code fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef salesforce fill:#dbeafe,stroke:#1d4ed8,color:#111827
  classDef person fill:#dcfce7,stroke:#15803d,color:#111827
  class ERP,API code
  class REQ,FLOW,TASK,CLOSE,DASH salesforce
  class CONFIRM person
```

*Implemented in the practice org. Every order and project is invented. [Image](docs/images/architecture_c_readiness.png).*

**Example:** the target date is 1 June 2027. One part moves from 10 May to 21 June, so the project is blocked and 20 days
late.

- **The ERP sends facts, and Salesforce decides.** The rule exists in one place.
- **Repeated messages change nothing,** and older ones are set aside.
- **"At risk"** means that a part arrives in the last 14 days before the target date. The 14 days are an assumption.

### D. Responsible AI: implemented for public data

```mermaid
flowchart TB
  accTitle: Responsible AI, implemented for public data
  accDescr: Rules answer known conflicts. The AI agent researches the rest. Code checks its evidence. A person reviews every answer. Only approved answers prepare Salesforce records, and unclear ones are held back.
  CASE["Two sources disagree"] --> RULES["Fixed rules"]
  RULES -->|"known pattern"| REVIEW["<b>A person decides</b>"]
  RULES -->|"unresolved"| AGENT["<b>Python AI agent</b><br/>searches documents,<br/>collects evidence"]
  AGENT --> VERIFY["Code checks quotes<br/>and calculations"]
  VERIFY --> REVIEW
  REVIEW -->|"approved or corrected"| GOLD["Prepared as a new record"]
  REVIEW -->|"not enough evidence"| HOLD["Held back"]
  GOLD --> SF["Salesforce master data:<br/>controlled load only"]
  classDef code fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef salesforce fill:#dbeafe,stroke:#1d4ed8,color:#111827
  classDef ai fill:#ffedd5,stroke:#c2410c,color:#111827
  classDef person fill:#dcfce7,stroke:#15803d,color:#111827
  class CASE,RULES,VERIFY,GOLD,HOLD code
  class AGENT ai
  class REVIEW person
  class SF salesforce
```

*Implemented in Python. It is not Agentforce, Salesforce's own agent product.
[Image](docs/images/architecture_d_ai_agent.png).*

## 5. Working Salesforce application

These are real screens from the practice org.

### One generator, one enterprise ID

![Salesforce page of the generator Fort Myers 612-CT1, with its account Florida Power & Light Co and its enterprise ID AST-000017](reports/figures/salesforce_enterprise_id.png)

![The two System References of the same generator: 612-CT1 in EIA, matched by exact ID, and 612-PFM3A in EPA, matched by the crosswalk](reports/figures/salesforce_system_references.png)

*Public data, 26 December 2026. EIA and EPA use different numbers for this generator. Salesforce gives it one enterprise
ID and keeps both numbers. The operator is not a customer.*

### A late part blocks a project

![Salesforce page of an invented installation project: target date 1 June 2027, latest arrival 21 June 2027, 20 days late, readiness Blocked, and one open task for the owner](reports/figures/salesforce_blocked_project.png)

*An Installation Project, 25 December 2026. It has its own enterprise ID and is linked to its customer, opportunity and
turbine. Salesforce calculated the 20 days, set the project to Blocked and created the task. All names are invented.*

### The rule that decides

![Flow Builder diagram of the active Set Readiness Flow: it asks when the last part arrives and sets the project to Blocked, At risk, Ready or Not assessed](reports/figures/salesforce_flow_set_readiness.png)

*The Set Readiness Flow, active in the practice org, 26 December 2026. Only a person's confirmation can make a project Ready.*

### The dashboard for managers

![Dashboard in Salesforce with three parts: projects by readiness, late parts with days late, and open tasks with their owner](reports/figures/salesforce_installation_readiness.png)

*Built with standard Salesforce reports, 26 December 2026. All projects, orders and dates are invented.*

| Question | Answer on the dashboard |
|---|---|
| How many can start on time? | 2 of 6 projects are blocked, 1 is at risk, and 3 are not assessed yet |
| What is late, and by how long? | A turbine blade set by 26 days, and a rotor bearing set by 5 days |
| Is someone working on it? | 3 open tasks, one for each blocked or at-risk project |

### The five-minute demo

| Minute | Show | Point |
|---|---|---|
| 1 | A public operator and one of its generators | Public data, checked, loaded and read back |
| 2 | The generator's enterprise ID and its System References | Each system keeps its own number, and one ID connects them |
| 3 | An installation project turning from Ready to Blocked | The ERP sends a date, and Salesforce decides |
| 4 | The two Flows, then the same message again | One rule, one task, nothing added twice |
| 5 | The dashboard | What is blocked, by how long, and who has a task |

[The demo guide](docs/demo.md) has the starting state, the commands, what should happen, and how to put everything back.

## 6. AI and responsible automation

| Tool | Best for |
|---|---|
| **Salesforce Flow** | Fixed rules that must give the same answer every time |
| **Python integration** | Connecting systems: checks, ID mapping, retries and a log |
| **Python AI agent** | Research in public documents, which fixed rules cannot do |

### The path of a conflict, in numbers

```mermaid
flowchart TB
  accTitle: The master data agent in numbers
  accDescr: Of 206 generators, 122 agree and 84 have 89 conflicts. Rules answer 16 conflicts and leave 73 open. The AI agent has researched 18 of them. A person decides. 135 generators are settled and sent to Salesforce as new records.
  SRC["EPA and EIA<br/>206 generators"] --> CMP["Compare"]
  CMP -->|"89 conflicts"| RULES["Rules"]
  RULES -->|"16 known patterns"| QUEUE[("Review queue")]
  RULES -->|"73 left open"| AGENT["AI agent<br/>18 researched so far"]
  AGENT -->|"answer + evidence"| QUEUE
  QUEUE --> PERSON(["Person decides"])
  PERSON --> GOLD[("Golden record")]
  CMP -->|"122 agree"| GOLD
  GOLD -->|"135 settled,<br/>new records only"| CRM["Salesforce practice org<br/>the master"]
  classDef code fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef salesforce fill:#dbeafe,stroke:#1d4ed8,color:#111827
  classDef ai fill:#ffedd5,stroke:#c2410c,color:#111827
  classDef person fill:#dcfce7,stroke:#15803d,color:#111827
  class SRC,CMP,RULES,QUEUE,GOLD code
  class AGENT ai
  class PERSON person
  class CRM salesforce
```

1. **Compare.** EPA and EIA describe the same 206 generators. For 122 of them the values agree: capacity within 5%, and
   start years less than 2 years apart. The other 84 have 89 conflicts, because some differ in both values.
2. **Rules** recognize a known pattern in 16 conflicts and leave 73 open.
3. **The AI agent** has researched 18 of those 73 and proposes an answer with evidence. The other 55 wait.
4. **A person** approves, corrects or rejects every proposal, or says that it cannot be decided.
5. **The golden record** is the prepared list. The 122 that agree, plus 13 that a person settled, make 135.
6. **Salesforce** receives only those 135. The other 71 generators are held back.

### Did the AI help?

The same 15 reviewed answers, `PUBLIC-OBSERVED`:

| | Right | Wrong | Missed |
|---|---|---|---|
| Rules alone | 13 | 0 | 2 |
| Rules and agent | 13 | 1 | 1 |

**The agent did not raise the number of right answers.** Its value is the research: it finds the page, quotes it, and
says when the evidence is not enough. A run cost about $0.08 on average, over 25 runs. The test is small: AI helped to
draft the labels, one person checked them, and the rules were written after seeing the same cases.

**One mistake, caught by a person.** For one plant, EPA says a steam turbine started in 1999 and EIA says 2002. The agent
found the right page, but concluded that EPA was wrong. The reviewer corrected it: both years are right, because they
describe different machines.

**That is why a person decides.** The agent has no tool to approve an answer or change a record. Each case has a step
limit and a cost limit. Every tool call and every decision is logged. [The full story](docs/master_data_agent.md).

## 7. Implementation roadmap

| Area | Status | Details |
|---|---|---|
| Master records and enterprise IDs | Implemented in the practice org | Public operators and generators; invented customer, opportunity and projects. No site record yet |
| Master data governance | Partly implemented | 12 validation rules, protected corrections, decision log. Approval inside Salesforce is planned |
| ERP workflow, Flows, dashboard | Implemented with `SIMULATED` orders and projects | One way: nothing is sent back to the ERP |
| AI research on conflicts | Implemented in Python | 18 of 73 open conflicts researched |
| Security | Partly implemented | Salesforce refused the script's user when it tried to change or delete a generator. Company login, user roles and monitoring are planned |
| SAP, OnePM, calendar, finance | `PLANNED` | Nothing built |
| Prediction, crew planning, project agent | `PLANNED` | [Hourly data](reports/readiness.md) is checked for 2 units at 1 plant |

**What a company could do next.** A proposal, not a commitment:

1. **Discover.** Map the process, who owns each field, each system's IDs, and today's numbers.
2. **Pilot.** Try the master data and one workflow with real roles and a few typical projects.
3. **Integrate.** Connect the real systems with their owners. Test access, retries, volume and monitoring.
4. **Measure.** Compare use, results, cost and safety with the starting point. Expand only if it works.

**Limits:**

- **Salesforce is a free practice org,** not a company system.
- **Public data only.** There are no sensors from inside the turbine, and load is measured before the plant's own use.
- **Some generators are missing.** 15 of Florida's 187 turbine units have no link between EPA and EIA.
- **One person reviewed everything.** 28 of the 34 final decisions were approved in two groups, not one by one.
- **The review page has no login.** It is made for one person on one computer.

[All known problems](docs/current_state.md#known-problems) and [the full plan](docs/implementation_plan.md).

## 8. Technical documentation and evidence

You need Python 3.12. The tests need no keys, no downloads and no Salesforce org, because stand-ins replace the outside
systems. GitHub runs them on Windows and Linux after every push.

```
git clone https://github.com/alanmossinger/gas-turbine-salesforce-ai-workflows.git
cd gas-turbine-salesforce-ai-workflows
python -m venv .venv
.venv\Scripts\activate          # macOS or Linux: source .venv/bin/activate
pip install -c requirements.lock -e ".[dev]"
pytest
```

[Run the whole project](docs/run_it.md) lists all 20 steps, which of them need a key or a Salesforce org, and what you can
reproduce.

| Topic | Documents |
|---|---|
| Architecture | [Detailed diagrams](docs/architecture.md) · [decision records](docs/decisions) |
| Salesforce master data | [Design and field ownership](docs/salesforce_master.md) · [log, with what went wrong](reports/stage_02_salesforce.md) · [setup guide](docs/crm_setup.md) · [setup files](salesforce) |
| Late part workflow | [Design, cases and results](docs/late_part_workflow.md) · [demo guide](docs/demo.md) |
| AI agent | [Results and lessons](docs/master_data_agent.md) · [why a person decides](docs/decisions/0004-rules-agent-and-person.md) |
| Evidence | [Data and AI results](reports/evidence_ledger.csv) · [Salesforce results](reports/salesforce_evidence.csv) · [baseline](reports/stage_00_baseline.md) · [published decisions](data/labels/decision_log.csv) |
| Plan | [Implementation plan](docs/implementation_plan.md) · [current state and known problems](docs/current_state.md) |
| Data | [Data model](docs/data_model.md) · [dictionary](docs/data_dictionary.md) · [SQL](sql) · [data foundation](reports/stage_01_data.md) · [hourly data readiness](reports/readiness.md) |
| Public data studies | [Planned gas turbines](reports/planned_projects.md) · [unit screening](reports/unit_screening.md) · [data gathering notebook](notebooks/01_data_gathering.ipynb) |
| Terms | [Glossary in plain language](docs/glossary.md) |

**Sources:** EPA Clean Air Markets data, the EPA-EIA Power Sector Data Crosswalk, EIA Forms 860 and 860M, and Florida
utilities' ten-year site plans. Weather data by [Open-Meteo.com](https://open-meteo.com/), licensed CC BY 4.0.
