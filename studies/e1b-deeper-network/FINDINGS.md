## Verdict

NO-GO. We repeated e1's decisive lesion test on the deeper layers (conv3, conv4, conv5) of three Conv6Net networks, where filters are more specialised than in Conv2Net's first layer. No connectivity edge predicts which pairs of filters can cover for each other when one is removed. As pre-registered on 2026-12-09, connectivity is closed as a selection signal for this project. It stays an analysis tool, study e2 does not start, and W3 uses Taylor importance with adaptive capacity.

## Evidence

All numbers come from three clean-protocol Conv6Net networks (seeds 42, 43, 44; best validation accuracy 90.2, 88.7, 89.7) and the 5,000 validation images. Nothing in this study read the test set. Run `20261209-1549-server-e1b` took about 22.5 hours on one RTX 2080. `results/verdict.json` and `results/e1b_results.csv` hold every number.

| Check | What passing needed | Result | Pass? |
|---|---|---|---|
| Selection (seed 42) | the edge with the highest mean Spearman agreement with the compensated interactions | partial correlation 0.056, Pearson 0.056, spatial-map correlation 0.045, co-drive 0.038 → partial chosen (a near tie) | — |
| B. Pair lesions | on seeds 43 and 44, in at least 2 of 3 layers: Spearman ≥ 0.3 and above kernel cosine and the importance product | seed 43: 0.076, 0.037, 0.045; seed 44: 0.116, 0.107, 0.030 | **no** (0 of 6 cells) |
| R. Reliability | split-half ≥ 0.8 in every layer of every network | 0.90–0.97 | yes |

On the confirmation seeds, with the next layer refit, every edge is weak. The mean agreement over the six cells is:
- partial correlation 0.07, Pearson 0.07, co-drive 0.07 and spatial maps 0.07;
- the kernel-cosine baseline 0.05 and the importance-product baseline 0.01.

The best single cell for any edge is 0.13.

## Why we think this happened

**Deeper layers are as redundant as conv1 once the next layer can re-weight.** With the next conv refit by least squares, removing a single filter costs a median 0.0011 nats of validation cross-entropy, against 0.013 nats with the next layer frozen. Pair interactions are tiny: the 95th percentile is 0.0004 nats. That is the same picture as conv1 in e1. The "more specialised" premise behind this study did not hold at the level that matters for removal. The network can almost always rebuild a lost filter from the others.

**When the interactions are small and noisy, correlation finds only a faint ordering.** Every edge picks up a weak positive signal of about 0.07. The baselines are lower (kernel cosine 0.05, importance product 0.01), so connectivity carries a little information about redundancy. It is nowhere near enough to rank pairs, and co-drive, the edge designed for this purpose, did no better than plain correlation.

**Exploratory: with the next layer frozen, the agreement roughly doubles.** In that mode partial correlation reaches 0.13–0.19 (mean 0.16 on seeds 43 and 44). Interactions are about thirty times larger there, but they reflect damage that the network could repair, not real dependence. This mode was exploratory and does not change the verdict.

**Activity flow repeats e1 (exploratory).** Partial correlation predicts held-out filter activity at 0.86–0.94, against 0.69–0.76 for Pearson. As in e1, that reflects how stable the activity is, not what the network depends on.

## Limits

- Three networks of one architecture on CIFAR-10; three middle and deep layers.
- Pair lesions test redundancy between two units at a time. Larger set removals could show structure that pairs cannot. That would be a new study.
- On seed 42 the selection was a near tie between partial and Pearson correlation. Pearson does equally badly on the confirmation seeds (mean 0.07, best 0.13), so the choice does not affect the verdict.

## What this means for the project

This is the second pre-registered NO-GO for connectivity as a guide to what a network can lose: first in Conv2Net's conv1 (e1), now in Conv6Net's deeper layers (e1b). Together with R0 and S2 (ASF-S/AFC-Prune), the evidence says that functional-connectivity measures inside these networks are reliable descriptions, but they do not track what the network depends on. Connectivity (eAFC) stays an analysis tool. We do not test it further as a selection signal.
