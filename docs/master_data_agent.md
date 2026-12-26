# Master data agent

*Evidence: `PUBLIC-OBSERVED` for the conflicts and the test, `LIVE-PRACTICE-ORG` for the records in Salesforce, and
`SIMULATED` for customer matching. Back to [the overview](../README.md).*

**The problem.** Two U.S. agencies, EPA and EIA, describe the same generators and often
disagree. In Florida, 84 of 206 generators have a different capacity or start year. If the
wrong value is loaded into a CRM, the quotes and service plans built on it can be wrong too.

**The approach.** Simple rules answer the known patterns. An AI agent researches the rest in
public documents. A person decides. Only settled records reach the CRM.

```mermaid
flowchart TB
    SRC["EPA and EIA<br/>206 generators"] --> CMP["Compare"]
    CMP -->|"89 conflicts"| RULES["Rules"]
    RULES -->|"16 known patterns"| QUEUE[("Review queue")]
    RULES -->|"73 left open"| AGENT["AI agent<br/>18 researched so far"]
    AGENT -->|"answer + evidence"| QUEUE
    QUEUE --> PERSON(["Person decides"])
    PERSON --> GOLD[("Golden record")]
    CMP -->|"122 agree"| GOLD
    GOLD -->|"135 settled,<br/>new records only"| CRM["Salesforce practice org<br/>the master"]
```

## The result so far

![Bar chart: 18 of 89 conflicts are settled, 16 need more evidence, and 55 have no answer yet](../reports/figures/stage3b_conflict_results.png)

| Check | Result |
|---|---|
| Records in Salesforce | 135 generators and 16 operators; every value sent matched when read back |
| Loading again | Adds 0 records and leaves existing ones unchanged, also when a person has corrected them |
| Generators held back | 71, because at least one value is still open |
| Test on 15 reviewed answers, rules alone | 13 right, 0 wrong, 2 missed |
| Same test, rules and agent | 13 right, 1 wrong, 1 missed |
| Customer matching, on made-up records | All 39 true matches found among 43 records, no false merge |
| Cost of the agent | About $0.08 per run, on average over 25 runs |

## What I learned

The agent did not beat the rules on accuracy. Its value is the research:
it finds the page, quotes it, and says when the evidence is not enough. In the test it gave
one wrong answer with a convincing reason. That is why a person decides.

## How to use AI on master data without losing control

Let AI do the research, and keep the decision with a person. In practice that means five
things:

| Principle | Why it matters | In this project |
|---|---|---|
| Use simple rules first | They are free, give the same answer every time, and are easy to check | Rules answered 16 of the 89 conflicts |
| Let the AI propose, never change | A wrong answer can then be stopped before it spreads | The agent has no tool to approve an answer or change a record |
| Check its evidence with code | AI can sound sure and still be wrong | Code redoes every calculation and checks that every quote is on the page |
| Let a person decide, and log it | Someone is responsible, and the reason can be found later | Each decision has a name, a time and a reason; a correction is kept next to the agent's answer |
| Accept "cannot decide" | An open question is safer than a wrong value | 16 conflicts stay undecided, and those generators are not sent to the CRM |

## One mistake, caught by a person

At one Florida plant, EPA says a steam turbine started in 1999 and EIA says 2002.
The agent found the right page in the owner's site plan: the gas turbine was finished in 1999,
and the steam turbine was added in 2002. But it concluded that EPA was wrong. The reviewer
corrected it: both years are right, because they describe different machines. The log keeps
the agent's answer, the correction and the reason.

Each case also has a step limit and a cost limit, and every tool call is logged.

The reasons behind this design are in
[decision record 0004](decisions/0004-rules-agent-and-person.md).

## Limits of the test

- **The test is small.** It has 15 answers. The labels were drafted with an AI model and
  checked by one reviewer, and the rules were written after studying these same Florida cases.
- **One person reviewed everything.** 28 of the 34 final decisions were approved in two groups, not
  one by one.
- **The customer records in the matching test are made up,** with errors planted on purpose.
- **The cost limit is checked before each request,** so the last request can go over it. The highest case so far cost
  $0.12, against a limit of $0.50.
