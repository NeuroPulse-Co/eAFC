<!-- Lab log for study `e1-validation`. Newest entry first.
     Add an entry with `record.py log e1-validation`; the format is in standards/RECORDS.md. -->

# 2026-12-08 — NO-GO: reliable and predictive of activity, but not of lesions
Study: e1-validation · Author: Dewmina Wijekoon · Host: server, laptop · Commit: 529a9b2 (afcprune 9499772) · Runs: 20261208-2212-server-e1

## Run
| What | Command or run id | Result |
|---|---|---|
| e1 on the three clean Conv2Net networks (RTX 2080) | `record.py run e1-validation --tag e1 --outputs-dir ~/eafc_outputs/e1 -- experiments/run_e1.sh` → 20261208-2212-server-e1 | exit 0, 9.2 min; `verdict.json` go = false |
| Harvest | `record.py harvest --from yutharsan@…:/home/yutharsan/np_outputs` | run.yaml, results.csv ×3, verdict.json |
| Summary tables (laptop) | from the three results.csv, plus lesions.npz copied from the server (not committed) | `results/e1_checks.csv`, `results/conv1_lesion_sizes.csv` |

## Findings
- Selection on seed 42: partial correlation (lesion agreement 0.18) beat spatial-map correlation (0.08).
- A passes. Partial-correlation activity flow: conv1 0.98, conv2 0.94–0.96. Pearson: 0.84–0.86 and 0.76–0.80.
- R passes. Partial-correlation reliability is 0.99 on conv1 and 0.97 on conv2. The smoke test's low value came from its 100-image halves.
- B fails. The chosen edge scores 0.057 (seed 43) and 0.135 (seed 44) against a pass mark of 0.3. Pearson scores 0.182 and 0.160; kernel cosine −0.013 and −0.007.
- Exploratory:
  - The untrained network scores higher on A (0.995 and 0.990) and on R, so A and R reflect the inputs and the architecture, not learning.
  - With compensation, the median single-filter cost is 0.003 nats and pair interactions are about 0.0002 nats. Conv1 is highly redundant: 133–151 of 496 pairs correlate above 0.5.
  - With fixed weights, every edge agrees with the interactions at about zero.
  - On conv2 with fixed weights, partial correlation agrees at 0.09 on all three seeds.
  - In compensated mode, pairs in the same partial-correlation module interact 2–3× more than pairs in different modules, though the absolute values are tiny.
- Study closed negative; FINDINGS.md written.

## Next
- [ ] The owner confirms the verdict and the consequence agreed in advance: W3 uses Taylor importance with adaptive capacity, and eAFC becomes an analysis tool.
- [ ] Any follow-up (a deeper layer, larger set removals) is a new pre-registered study, not a re-scoring of this one.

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
