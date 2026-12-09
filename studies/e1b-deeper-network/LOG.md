<!-- Lab log for study `e1b-deeper-network`. Newest entry first.
     Add an entry with `record.py log e1b-deeper-network`; the format is in standards/RECORDS.md. -->

# 2026-12-08 — Study set up after e1's NO-GO; Conv6Net networks training
Study: e1b-deeper-network · Author: Dewmina Wijekoon · Host: laptop, server · Commit: none yet · Runs: none

## Run
| What | Command or run id | Result |
|---|---|---|
| Dense Conv6Net, clean protocol, seeds 42–44 (server, tmux `afcp_dense6`) | `cifar10/run.sh 1 --model conv6net --protocol clean --seed {42,43,44} --run-id afcp_dense_s{seed}` (same recipe and code as the Conv2Net networks) | done, 100 epochs each. Best validation accuracy: 90.20 / 88.68 / 89.70. Step 1 gate (test accuracy ≥ paper 88.10 − 1.5): 89.79 / 88.16 / 89.66, passes |
| Unit tests | `python -m pytest` | 20 passed |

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
