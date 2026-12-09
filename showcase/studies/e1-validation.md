---
id: e1-validation
repo: eAFC
title: Is effective AFC a trustworthy map of a network?
workstream: W6
status: closed-negative
owner:
- Dewmina Wijekoon
started: '2026-12-08'
closed: '2026-12-08'
summary: 'Before we let our own connectivity measure, effective artificial functional connectivity (eAFC),
  decide anything, we test it the way neuroscience tests a brain connectivity map: does it predict held-out
  activity, does it give the same answer on different images, and does it predict which pairs of filters
  can cover for each other when we remove them?'
question: 'Do the within-layer edges of effective artificial functional connectivity (eAFC) describe a
  trained network well enough to trust: do they predict held-out activity, are they reliable, and do they
  predict the damage done by removing pairs of filters?'
hypothesis: 'Filters that carry the same information can stand in for each other. If eAFC''s within-layer
  edges capture that shared information, then pairs with strong positive edges should show positive lesion
  interactions: removing both costs more than the two single removals added up, once the next layer is
  allowed to re-weight its inputs. Partial correlation should also predict held-out activity better than
  plain Pearson correlation, as it does for brain data (Cole et al. 2016), because it removes drive shared
  by many filters.'
success_criterion: 'Networks: the three clean-protocol Conv2Net networks from AFC-Prune S1 (seeds 42,
  43, 44), using the 5,000 validation images only. Selection: of the two eAFC candidate edges (partial
  correlation of pooled activations, and correlation of whole spatial maps), the one with the higher lesion
  agreement on seed 42 is chosen; seeds 43 and 44 confirm it. (A) Activity flow: on every network and
  both conv layers, partial-correlation activity flow predicts held-out activations better than Pearson
  activity flow (mean held-out correlation, fit on one half of the images and tested on the other, both
  directions averaged). (R) Reliability: the chosen edge''s split-half reliability (even- versus odd-indexed
  images) is at least 0.8 on every network and both layers. (B) Lesions: on seeds 43 and 44, the Spearman
  correlation between the chosen edge and the pair interactions I_ij = Δ(i,j) − Δ(i) − Δ(j) of conv1 filters,
  where Δ is the increase in validation cross-entropy after removal with least-squares compensation of
  conv2, is at least 0.3 and higher than both Pearson FC''s and kernel cosine similarity''s. GO if A,
  R and B all hold; then study e2 (capacity pilot) starts. Otherwise eAFC stays an analysis tool and the
  continual learning work uses Taylor importance with adaptive capacity. Exploratory only, never part
  of the verdict: lesions without compensation (conv1 and conv2), within- versus across-module interactions,
  the untrained-network null, and the exact between-layer contribution maps.'
criterion: pre_registered
verdict: 'NO-GO. eAFC''s within-layer edges are reliable (split-half 0.97 to 0.99) and predict held-out
  activity better than plain Pearson connectivity (0.94 to 0.98 against 0.76 to 0.86), so checks A and
  R pass. But they fail the lesion test that matters: partial correlation, chosen on seed 42, agrees with
  the pair-lesion interactions at only 0.06 and 0.14 on the confirmation seeds (pass mark 0.3), below
  plain Pearson correlation (0.18 and 0.16). As pre-registered, eAFC stays an analysis tool and does not
  drive the continual learning method. An untrained network passes A and R even more easily, so those
  two checks reflect the images and architecture, not learning.'
key_results:
- label: 'B: lesion agreement of the chosen eAFC edge (partial correlation), mean of seeds 43 and 44'
  value: 0.096
  unit: Spearman correlation
  split: val
  n_seeds: 2
  compare:
    label: pass mark
    value: 0.3
- label: 'B: lesion agreement of plain Pearson correlation, mean of seeds 43 and 44'
  value: 0.171
  unit: Spearman correlation
  split: val
  n_seeds: 2
  compare:
    label: pass mark
    value: 0.3
- label: 'A: activity flow, partial correlation, conv2, mean of 3 seeds'
  value: 0.95
  unit: held-out correlation
  split: val
  n_seeds: 3
  compare:
    label: untrained network
    value: 0.99
- label: 'R: split-half reliability of partial correlation, conv1, mean of 3 seeds'
  value: 0.989
  unit: correlation
  split: val
  n_seeds: 3
  compare:
    label: pass mark
    value: 0.8
evidence:
- type: table
  title: Every pre-registered number, per network
  caption: 'Look at the rows for check B. The pass mark was a Spearman correlation of 0.3 on seeds 43
    and 44. The chosen eAFC edge reaches 0.06 and 0.14, and plain Pearson correlation does better than
    it on every seed. Then compare the untrained-network rows with the trained ones: an untrained network
    predicts its own activity even better, so passing check A says nothing about what the network learned.'
  split: val
  columns:
  - key: check
    label: Check
  - key: layer
    label: Layer
  - key: edge
    label: Edge
  - key: network
    label: Network
  - key: value
    label: Value
  rows:
  - check: R reliability (split-half)
    layer: conv1
    edge: partial correlation (eAFC)
    network: seed 42
    value: 0.991
  - check: A activity flow (held-out r)
    layer: conv1
    edge: Pearson correlation (plain FC)
    network: seed 42
    value: 0.845
  - check: A activity flow (held-out r)
    layer: conv1
    edge: partial correlation (eAFC)
    network: seed 42
    value: 0.981
  - check: R reliability (split-half)
    layer: conv2
    edge: partial correlation (eAFC)
    network: seed 42
    value: 0.971
  - check: A activity flow (held-out r)
    layer: conv2
    edge: Pearson correlation (plain FC)
    network: seed 42
    value: 0.773
  - check: A activity flow (held-out r)
    layer: conv2
    edge: partial correlation (eAFC)
    network: seed 42
    value: 0.954
  - check: Lesion agreement, fixed weights (Spearman, exploratory)
    layer: conv2
    edge: partial correlation (eAFC)
    network: seed 42
    value: 0.092
  - check: Lesion agreement, fixed weights (Spearman, exploratory)
    layer: conv2
    edge: Pearson correlation (plain FC)
    network: seed 42
    value: -0.033
  - check: Lesion agreement, fixed weights (Spearman, exploratory)
    layer: conv1
    edge: partial correlation (eAFC)
    network: seed 42
    value: -0.005
  - check: Lesion agreement, fixed weights (Spearman, exploratory)
    layer: conv1
    edge: Pearson correlation (plain FC)
    network: seed 42
    value: 0.038
  - check: B lesion agreement, compensated (Spearman)
    layer: conv1
    edge: partial correlation (eAFC)
    network: seed 42
    value: 0.182
  - check: B lesion agreement, compensated (Spearman)
    layer: conv1
    edge: spatial-map correlation (eAFC)
    network: seed 42
    value: 0.076
  - check: B lesion agreement, compensated (Spearman)
    layer: conv1
    edge: Pearson correlation (plain FC)
    network: seed 42
    value: 0.189
  - check: B lesion agreement, compensated (Spearman)
    layer: conv1
    edge: kernel cosine (weights)
    network: seed 42
    value: 0.019
  - check: A activity flow, untrained network (held-out r)
    layer: conv1
    edge: Pearson correlation (plain FC)
    network: seed 42
    value: 0.888
  - check: A activity flow, untrained network (held-out r)
    layer: conv1
    edge: partial correlation (eAFC)
    network: seed 42
    value: 0.995
  - check: A activity flow, untrained network (held-out r)
    layer: conv2
    edge: Pearson correlation (plain FC)
    network: seed 42
    value: 0.872
  - check: A activity flow, untrained network (held-out r)
    layer: conv2
    edge: partial correlation (eAFC)
    network: seed 42
    value: 0.99
  - check: R reliability (split-half)
    layer: conv1
    edge: partial correlation (eAFC)
    network: seed 43
    value: 0.99
  - check: A activity flow (held-out r)
    layer: conv1
    edge: Pearson correlation (plain FC)
    network: seed 43
    value: 0.84
  - check: A activity flow (held-out r)
    layer: conv1
    edge: partial correlation (eAFC)
    network: seed 43
    value: 0.981
  - check: R reliability (split-half)
    layer: conv2
    edge: partial correlation (eAFC)
    network: seed 43
    value: 0.972
  - check: A activity flow (held-out r)
    layer: conv2
    edge: Pearson correlation (plain FC)
    network: seed 43
    value: 0.76
  - check: A activity flow (held-out r)
    layer: conv2
    edge: partial correlation (eAFC)
    network: seed 43
    value: 0.939
  - check: Lesion agreement, fixed weights (Spearman, exploratory)
    layer: conv2
    edge: partial correlation (eAFC)
    network: seed 43
    value: 0.089
  - check: Lesion agreement, fixed weights (Spearman, exploratory)
    layer: conv2
    edge: Pearson correlation (plain FC)
    network: seed 43
    value: -0.004
  - check: Lesion agreement, fixed weights (Spearman, exploratory)
    layer: conv1
    edge: partial correlation (eAFC)
    network: seed 43
    value: 0.029
  - check: Lesion agreement, fixed weights (Spearman, exploratory)
    layer: conv1
    edge: Pearson correlation (plain FC)
    network: seed 43
    value: -0.004
  - check: B lesion agreement, compensated (Spearman)
    layer: conv1
    edge: partial correlation (eAFC)
    network: seed 43
    value: 0.057
  - check: B lesion agreement, compensated (Spearman)
    layer: conv1
    edge: spatial-map correlation (eAFC)
    network: seed 43
    value: 0.069
  - check: B lesion agreement, compensated (Spearman)
    layer: conv1
    edge: Pearson correlation (plain FC)
    network: seed 43
    value: 0.182
  - check: B lesion agreement, compensated (Spearman)
    layer: conv1
    edge: kernel cosine (weights)
    network: seed 43
    value: -0.013
  - check: A activity flow, untrained network (held-out r)
    layer: conv1
    edge: Pearson correlation (plain FC)
    network: seed 43
    value: 0.888
  - check: A activity flow, untrained network (held-out r)
    layer: conv1
    edge: partial correlation (eAFC)
    network: seed 43
    value: 0.995
  - check: A activity flow, untrained network (held-out r)
    layer: conv2
    edge: Pearson correlation (plain FC)
    network: seed 43
    value: 0.872
  - check: A activity flow, untrained network (held-out r)
    layer: conv2
    edge: partial correlation (eAFC)
    network: seed 43
    value: 0.99
  - check: R reliability (split-half)
    layer: conv1
    edge: partial correlation (eAFC)
    network: seed 44
    value: 0.986
  - check: A activity flow (held-out r)
    layer: conv1
    edge: Pearson correlation (plain FC)
    network: seed 44
    value: 0.859
  - check: A activity flow (held-out r)
    layer: conv1
    edge: partial correlation (eAFC)
    network: seed 44
    value: 0.985
  - check: R reliability (split-half)
    layer: conv2
    edge: partial correlation (eAFC)
    network: seed 44
    value: 0.971
  - check: A activity flow (held-out r)
    layer: conv2
    edge: Pearson correlation (plain FC)
    network: seed 44
    value: 0.798
  - check: A activity flow (held-out r)
    layer: conv2
    edge: partial correlation (eAFC)
    network: seed 44
    value: 0.957
  - check: Lesion agreement, fixed weights (Spearman, exploratory)
    layer: conv2
    edge: partial correlation (eAFC)
    network: seed 44
    value: 0.09
  - check: Lesion agreement, fixed weights (Spearman, exploratory)
    layer: conv2
    edge: Pearson correlation (plain FC)
    network: seed 44
    value: -0.001
  - check: Lesion agreement, fixed weights (Spearman, exploratory)
    layer: conv1
    edge: partial correlation (eAFC)
    network: seed 44
    value: 0.091
  - check: Lesion agreement, fixed weights (Spearman, exploratory)
    layer: conv1
    edge: Pearson correlation (plain FC)
    network: seed 44
    value: -0.04
  - check: B lesion agreement, compensated (Spearman)
    layer: conv1
    edge: partial correlation (eAFC)
    network: seed 44
    value: 0.135
  - check: B lesion agreement, compensated (Spearman)
    layer: conv1
    edge: spatial-map correlation (eAFC)
    network: seed 44
    value: 0.019
  - check: B lesion agreement, compensated (Spearman)
    layer: conv1
    edge: Pearson correlation (plain FC)
    network: seed 44
    value: 0.16
  - check: B lesion agreement, compensated (Spearman)
    layer: conv1
    edge: kernel cosine (weights)
    network: seed 44
    value: -0.007
  - check: A activity flow, untrained network (held-out r)
    layer: conv1
    edge: Pearson correlation (plain FC)
    network: seed 44
    value: 0.888
  - check: A activity flow, untrained network (held-out r)
    layer: conv1
    edge: partial correlation (eAFC)
    network: seed 44
    value: 0.995
  - check: A activity flow, untrained network (held-out r)
    layer: conv2
    edge: Pearson correlation (plain FC)
    network: seed 44
    value: 0.872
  - check: A activity flow, untrained network (held-out r)
    layer: conv2
    edge: partial correlation (eAFC)
    network: seed 44
    value: 0.99
  data: ../data/e1-validation/evidence-01-every-pre-registered-number-per-network.csv
  source_url: https://github.com/NeuroPulse-Co/eAFC/blob/main/studies/e1-validation/results/e1_checks.csv
- type: table
  title: How much removing conv1 filters actually costs (exploratory)
  caption: Validation cross-entropy changes, in nats, for removing one or two of conv1's 32 filters. Once
    conv2 is refit by least squares, the typical single removal costs 0.003 nats against 0.1 to 0.15 without
    the refit, and pair interactions are about 0.0002. Conv1 is so redundant that almost any filter can
    be rebuilt from the others, which leaves little for any edge to rank.
  split: val
  columns:
  - key: network
    label: Network
  - key: mode
    label: Next layer
  - key: single_median
    label: Median single cost (nats)
  - key: pair_median
    label: Median pair cost (nats)
  - key: I_median
    label: Median pair interaction (nats)
  - key: I_mean_top10_pearson
    label: Interaction, 10 most correlated pairs
  - key: I_mean_all
    label: Interaction, all pairs
  - key: pairs_r_over_0_5
    label: Pairs with r > 0.5
  rows:
  - network: seed 42
    mode: fixed
    single_median: 0.1468
    pair_median: 0.3424
    I_median: 0.01137
    I_mean_top10_pearson: 0.02025
    I_mean_all: 0.02909
    pairs_r_over_0_5: 140
  - network: seed 42
    mode: compensated
    single_median: 0.0031
    pair_median: 0.0071
    I_median: 0.00019
    I_mean_top10_pearson: 0.00192
    I_mean_all: 0.00045
    pairs_r_over_0_5: 140
  - network: seed 43
    mode: fixed
    single_median: 0.0896
    pair_median: 0.3145
    I_median: 0.00657
    I_mean_top10_pearson: -0.00945
    I_mean_all: 0.02347
    pairs_r_over_0_5: 133
  - network: seed 43
    mode: compensated
    single_median: 0.0044
    pair_median: 0.0101
    I_median: 0.00036
    I_mean_top10_pearson: 0.00091
    I_mean_all: 0.00059
    pairs_r_over_0_5: 133
  - network: seed 44
    mode: fixed
    single_median: 0.1293
    pair_median: 0.3191
    I_median: 0.00675
    I_mean_top10_pearson: 0.05182
    I_mean_all: 0.02255
    pairs_r_over_0_5: 151
  - network: seed 44
    mode: compensated
    single_median: 0.0027
    pair_median: 0.006
    I_median: 0.00018
    I_mean_top10_pearson: 0.00087
    I_mean_all: 0.00032
    pairs_r_over_0_5: 151
  data: ../data/e1-validation/evidence-02-how-much-removing-conv1-filters-actually-costs-e.csv
  source_url: https://github.com/NeuroPulse-Co/eAFC/blob/main/studies/e1-validation/results/conv1_lesion_sizes.csv
runs:
- id: 20261208-2212-server-e1
  started: '2026-12-08T22:12:34+05:30'
  host: server
  seed: null
  commit: 529a9b2
  exit_code: 0
  backfilled: false
code_url: https://github.com/NeuroPulse-Co/eAFC/tree/main/studies/e1-validation
---

<!-- Generated by record.py promote from studies/e1-validation/study.yaml and FINDINGS.md. Edit those files, not this one. -->

## Verdict

NO-GO. The within-layer edges of effective artificial functional connectivity (eAFC) are reliable, and they predict held-out activity well. But they do not predict which pairs of filters can cover for each other when removed, which is the one check that ties a connectivity map to what the network depends on. Plain Pearson correlation does slightly better on that check. As pre-registered on 2026-12-08, eAFC stays an analysis tool: it does not drive the continual learning method, and study e2 does not start.

## Evidence

All numbers come from the three clean-protocol Conv2Net networks (seeds 42, 43, 44) and the 5,000 validation images. The test set was never read. Run `20261208-2212-server-e1`; `results/verdict.json` and `results/e1_checks.csv` hold every number.

| Check | What passing needed | Result | Pass? |
|---|---|---|---|
| Selection (seed 42) | the eAFC edge that agrees best with the lesions | partial correlation 0.18, spatial-map correlation 0.08 → partial chosen | — |
| A. Activity flow | partial beats Pearson on every network and layer | conv1 0.98 against 0.84–0.86; conv2 0.94–0.96 against 0.76–0.80 | yes |
| R. Reliability | split-half ≥ 0.8 everywhere | 0.99 (conv1), 0.97 (conv2) | yes |
| B. Pair lesions | Spearman ≥ 0.3 on seeds 43 and 44, and above Pearson and kernel cosine | 0.06 and 0.14; Pearson 0.18 and 0.16; kernel cosine −0.01 and −0.01 | **no** |

## Why we think this happened

**Checks A and R are not evidence of learning.** An untrained network with recalibrated BatchNorm statistics scores *higher* on both: activity flow 0.995 (conv1) and 0.990 (conv2), and reliability above 0.97. The correlations between filters come mostly from the images and the architecture. Early filters see overlapping pixels, so their outputs correlate whether or not the network has learned anything. A connectivity map can be stable and predictive and still say nothing about what training built. The same trap caught PGI (Morcos et al. 2018 describe the general version).

**The lesion signal in conv1 is small, because conv1 is very redundant.** Once conv2 is refit by least squares, removing a single conv1 filter costs a median 0.003 nats of validation cross-entropy, against 0.09–0.15 nats without the refit. Pair interactions are around 0.0002 nats. In each network, 133–151 of the 496 filter pairs correlate above 0.5. Almost any conv1 filter can be rebuilt from the others, so there is little to rank. The ranking that does exist is picked up weakly, and consistently, by plain Pearson correlation (0.16–0.19 on all three seeds). The ten most correlated pairs interact two to four times more than the average pair. Partial correlation removes exactly this shared variance, which is probably why it does worse.

**Without the refit, nothing predicts the interactions.** Fixed-weight interactions are a hundred times larger, but every edge agrees with them at about zero (−0.08 to 0.09). With the next layer frozen, removing two filters interacts through the network's nonlinearities, not through shared information.

## Limits

- The primary lesion test used conv1 only (32 filters, 496 pairs), because least-squares compensation needs a next conv layer. Conv1 turned out to be the most redundant layer, so this is a weak place to find structure. We chose it before we knew that, and the verdict stands. A deeper layer, or larger set removals, could behave differently. That would be a new study, not a re-scoring of this one.
- There are three networks of one small architecture, on CIFAR-10.
- The untrained-network null, module analysis and fixed-weight lesions are exploratory, as pre-registered.

## What this means for the project

This is the third functional-connectivity idea to fail a pre-registered test, after PGI in R0 and output-layer AFC in S2. This one failed on cleaner ground: the measure is exact, reliable and computed on the right units, and it still does not predict lesion damage better than plain correlation. As agreed in advance, the continual learning work (W3) goes ahead with Taylor importance and adaptive per-task capacity, and eAFC becomes an analysis tool for the thesis. Two observations may still be useful there. Plain correlation weakly predicts redundancy after compensation. And functional connectivity in small CNNs is dominated by input statistics, which an untrained network reproduces.
