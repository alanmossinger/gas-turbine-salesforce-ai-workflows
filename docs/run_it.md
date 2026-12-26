# Run the whole project

Install the project and run the tests first, as in [the README](../README.md#8-technical-documentation-and-evidence). The tests need no keys, no
downloads and no Salesforce org.

## What needs what

| Kind | Steps | Needs |
|---|---|---|
| Local tests | `pytest`, `ruff check .` | Nothing. Claude and Salesforce are replaced by stand-ins (`MOCK-TESTED`) |
| Public data, free | 1 to 5, 7, 11 to 14, 16 to 20 | Step 1 needs a free EPA key. The others use the files from the steps before |
| Paid AI | 6 | A Claude API key. About $0.08 per run |
| Salesforce, read or test only | 8, 9, 10 and 15 as written | A free Salesforce org and its keys |
| Salesforce, changes records | 8, 9 and 10 with the extra word | The same. Try the preview first |
| Late part workflow | [The demo guide](demo.md) | The same, with demo records only |

## The steps

To rebuild the results, copy `.env.example` to `.env` and add a free
[EPA API key](https://www.epa.gov/power-sector/cam-api-portal). Then run these in order:

| Step | Command |
|---|---|
| 1. Download the public data | `python -m gtperf.ingest` |
| 2. Download the owners' site plans | `python -m gtperf.documents` |
| 3. Find the conflicts | `python -m gtperf.conflicts` |
| 4. Restore the published decisions | `python -m gtperf.decisions restore` |
| 5. Send the rules' answers to the review queue | `python -m gtperf.rule_proposals` |
| 6. Research one case with the agent (paid, needs a Claude API key) | `python -m gtperf.agent.reconcile 7873-3` |
| 7. Review the answers | `streamlit run src/gtperf/review_page.py` |
| 8. Test the Salesforce setup, nothing saved; add `deploy` to save it | `python -m gtperf.integration.setup_crm` |
| 9. Preview the new records for Salesforce; add `load` to send them | `python -m gtperf.integration.crm` |
| 10. Preview the ID links; add `references` to send them | `python -m gtperf.integration.migrate` |
| 11. Build the unit registry | `python -m gtperf.master_data` |
| 12. Check and label every hour of operation | `python -m gtperf.readiness` |
| 13. Write the readiness report | `python -m gtperf.readiness_report` |
| 14. Build the SQL database and run its queries | `python -m gtperf.warehouse` |
| 15. Compare Salesforce with the golden record, read only | `python -m gtperf.integration.crm_check` |
| 16. Download 72 monthly EIA files (742 MB) | `python -m gtperf.eia860m` |
| 17. Read them into one table | `python -m gtperf.planned` |
| 18. Follow every planned gas turbine | `python -m gtperf.schedule` |
| 19. Write the report on planned start dates | `python -m gtperf.schedule_report` |
| 20. Recompute the headline numbers | `python -m gtperf.baseline` |

Steps 8, 9, 10 and 15 need a free Salesforce org. [The setup guide](crm_setup.md) explains how. Step 20 also needs the
results of steps 6 and 15.

## What you can reproduce

The 35 decisions, one of them later replaced by a new one, are in
[data/labels/decision_log.csv](../data/labels/decision_log.csv). Steps 1, 3 and 4 and the preview in step 9 give the
same 16 operators and 135 generators. This was checked in a fresh copy, with the same downloaded files.
The agent's own runs are not in the repository. Running it again costs money and can give other answers.
To make your own decisions, skip step 4 and use steps 5 to 7.
