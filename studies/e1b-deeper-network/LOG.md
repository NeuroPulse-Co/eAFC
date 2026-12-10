<!-- Lab log for study `e1b-deeper-network`. Newest entry first.
     Add an entry with `record.py log e1b-deeper-network`; the format is in standards/RECORDS.md. -->

# 2026-12-10 — e1b scored: NO-GO; no edge predicts pair-lesion interactions in Conv6Net's deeper layers
Study: e1b-deeper-network · Author: Dewmina Wijekoon · Host: server, laptop · Commit: 98fb60d · Runs: 20261209-1549-server-e1b

## Run
| What | Command or run id | Result |
|---|---|---|
| e1b on three Conv6Net networks (RTX 2080, tmux `eafc_e1b`) | `record.py run e1b-deeper-network --tag e1b --outputs-dir ~/eafc_outputs/e1b -- experiments/run_e1b.sh` → 20261209-1549-server-e1b | finished 2026-12-10 14:18, exit 0, about 22.5 h. It shared the GPU with x1 from 18:36 |
| Harvest | `uv run tools/record.py harvest e1b-deeper-network --from yutharsan@…:/home/yutharsan/np_outputs` | verdict.json and 3 × results.csv. Copied to `results/` and merged into `results/e1b_results.csv` |

## Findings
- **NO-GO under the locked criterion.**
  - Selection on seed 42 chose partial correlation (0.0564), essentially tied with Pearson (0.0561).
  - On seeds 43 and 44 it agrees with the compensated interactions at 0.076, 0.037 and 0.045 (seed 43), and 0.116, 0.107 and 0.030 (seed 44), across conv3, conv4 and conv5. The pass mark was ≥ 0.3 in 2 of 3 layers: 0 of 6 cells pass.
  - Reliability passes (0.90–0.97).
- **Every edge is weak** (confirmation-seed means, compensated): partial 0.068, Pearson 0.071, co-drive 0.071, spatial maps 0.065. Baselines: kernel cosine 0.053, importance product 0.012.
- **The deeper layers are redundant too** (exploratory).
  - With the next layer refit, the median single removal costs 0.0011 nats (0.013 when fixed).
  - Pair interactions have a 95th percentile of 0.0004 nats (0.014 when fixed).
  - The study's premise, that deeper filters are specialised enough to matter, does not hold once the next layer can re-weight.
- **Exploratory:** in fixed mode, partial correlation reaches 0.16 on average (0.13–0.19), still far below 0.3. Activity flow repeats e1: partial 0.86–0.94, Pearson 0.69–0.76.
- **Prediction check:** Claude predicted NO-GO beforehand, at about a 1-in-5 chance of passing. Outcome NO-GO.
- **Consequence agreed in advance:** connectivity is closed as a selection signal for the project and stays an analysis tool. e2 does not start. W6 has no further planned studies.

## Next
- [x] Write FINDINGS.md; close study.yaml (closed-negative).
- [ ] Owner commits. Optionally run `record.py promote e1b-deeper-network` for the showcase.

# 2026-12-08 — Study set up after e1's NO-GO; Conv6Net networks training
Study: e1b-deeper-network · Author: Dewmina Wijekoon · Host: laptop, server · Commit: none yet · Runs: none

## Run
| What | Command or run id | Result |
|---|---|---|
| Dense Conv6Net, clean protocol, seeds 42–44 (server, tmux `afcp_dense6`) | `cifar10/run.sh 1 --model conv6net --protocol clean --seed {42,43,44} --run-id afcp_dense_s{seed}` (same recipe and code as the Conv2Net networks) | done, 100 epochs each. Best validation accuracy: 90.20 / 88.68 / 89.70. Step 1 gate (test accuracy ≥ paper 88.10 − 1.5): 89.79 / 88.16 / 89.66, passes |
| Unit tests | `python -m pytest` | 20 passed (laptop and server) |
| Smoke test (fake images, random Conv6Net, CPU; not evidence) | `e1b_validate.py` twice on conv1 | all candidate and baseline agreement rows written; the second run reused the saved lesion files (resume works); a conv6 fixed lesion runs |
| e1b on the three Conv6Net networks (RTX 2080, tmux `eafc_e1b`) | `record.py run e1b-deeper-network --tag e1b --outputs-dir ~/eafc_outputs/e1b -- experiments/run_e1b.sh` → 20261209-1549-server-e1b | started 15:49; about 0.5 s per compensated lesion; about 10 h expected |

## Findings
- Why this study exists: e1-validation failed on Conv2Net's conv1, where a compensated removal costs a median 0.003 nats. The owner chose to repeat the decisive lesion test on a deeper network. This is a new study with its own criterion. It does not re-score e1.
- Design changes from e1, each fixed before any Conv6Net result:
  - Deeper layers (conv3, conv4, conv5).
  - Only the next conv is refit. `ls_compensate` receives a one-link CONV_SEQ; for Conv2Net this is identical.
  - Plain Pearson correlation becomes a candidate, since it did best in e1.
  - New candidate: co-drive, which is co-activation × the same downstream effect.
  - New baseline: the importance product Δi·Δj. Connectivity has to beat "both filters are individually important".
  - Activity flow is dropped from the verdict, because an untrained network passes it (e1).
- Training the dense Conv6Net networks reads the test set once, for step 1's accuracy gate. This is the same as for the Conv2Net networks, and nothing in e1b uses it.

- 2026-12-09: the owner approved the success criterion in study.yaml as written. No Conv6Net edge or lesion result existed then, so it is pre-registered and now locked. Claude's prediction, recorded beforehand: NO-GO, about a 1-in-5 chance of passing.

## Next
- [x] The owner approves the success criterion in study.yaml before the lesion run.
- [ ] Run `experiments/run_e1b.sh` through `record.py run` (about 9–15 h for the three networks).
