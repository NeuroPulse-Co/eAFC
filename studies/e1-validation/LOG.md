<!-- Lab log for study `e1-validation`. Newest entry first.
     Add an entry with `record.py log e1-validation`; the format is in standards/RECORDS.md. -->

# 2026-12-08 — Study set up; success criterion approved before any result exists
Study: e1-validation · Author: Dewmina Wijekoon · Host: laptop · Commit: none yet (afcprune at 9499772) · Runs: none

## Run
| What | Command or run id | Result |
|---|---|---|
| Unit tests | `python -m pytest` | 15 passed |
| Records check | `uv run tools/record.py check` | OK |
| End-to-end smoke test (fake images, random network, CPU; not evidence) | `e1_validate.py` ×2 + `e1_analyse.py` with patched splits (600 train / 200 val) | runs to completion, 57 result rows per network, verdict computed; about 8 min per network on CPU |

## Findings
- The owner approved the success criterion in `study.yaml` on 2026-12-08. No result existed then, so the criterion is pre-registered and now locked.
- Changes from the draft in the plan:
  - Redundancy predicts a *positive* interaction I_ij (the plan's draft had the sign reversed).
  - The eAFC edge is chosen on seed 42 and confirmed on seeds 43 and 44.
  - The primary lesion test covers conv1 only, because least-squares compensation needs a next conv.
  - O-information and redundancy-aware selection are deferred until A and B pass.
  - The untrained network is an exploratory null only. The shuffled-label network is not trained.
- Risk noted before running, which does not change the criterion: in the smoke test, partial correlation's split-half reliability was low (0.58 on conv1, 0.45 on conv2), against above 0.99 for whole-map correlation. Those halves held only 100 random images; the real halves hold 2,500. If partial correlation is the edge chosen on seed 42, criterion R is the one most likely to fail.
- A unit test confirms that compensated lesions detect redundancy: a duplicated filter costs about nothing to remove alone, but a lot together with its twin.

## Next
- [ ] Push the repo, then run `experiments/run_e1.sh` on the server through `record.py run`.
- [ ] Harvest, run `e1_analyse.py`, and score the verdict.
