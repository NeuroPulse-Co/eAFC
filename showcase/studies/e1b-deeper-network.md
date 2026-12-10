---
id: e1b-deeper-network
repo: eAFC
title: Does connectivity predict redundancy in a deeper network?
workstream: W6
status: closed-negative
owner:
- Dewmina Wijekoon
started: '2026-12-08'
closed: '2026-12-10'
summary: Our first test of effective AFC (study e1-validation) failed on a small two-layer network, where
  the first layer was so redundant that removing filters cost almost nothing. We repeat the decisive lesion
  test on the deeper layers of a six-layer network, where filters are more specialised, before we give
  up on connectivity as a guide for what a network can lose.
question: In the middle and deep layers of Conv6Net, does any within-layer connectivity edge predict which
  pairs of filters can cover for each other when removed, better than the filters' weights or their individual
  importance do?
hypothesis: Deeper filters are more specialised than first-layer filters, so removing them costs more
  and pair interactions are larger. If co-activation captures shared information, pairs with strong edges
  should show positive interactions (removing both costs more than the two single removals added up) once
  the next layer may re-weight its inputs. The edge that combines co-activation with a shared downstream
  effect (co-drive) should do best, because two filters can only stand in for each other if they also
  drive the next layer the same way.
success_criterion: 'This is a new study, written after e1-validation''s result and before any Conv6Net
  lesion or edge result exists. Networks: three Conv6Net networks trained with the clean protocol (seeds
  42, 43, 44; the same recipe as the Conv2Net networks), using the 5,000 validation images only. Layers:
  conv3, conv4 and conv5 (64, 64 and 128 filters). Ground truth: every single and pair removal in each
  layer, with the next conv layer (only that one) refit by least squares; the interaction is I_ij = Δ(i,j)
  − Δ(i) − Δ(j), where Δ is the increase in validation cross-entropy. Candidate edges: Pearson correlation
  and Ledoit-Wolf partial correlation of pooled activations, correlation of whole spatial maps, and co-drive
  (Pearson correlation times the cosine of the two filters'' exact contributions to the next layer). Selection:
  the candidate with the highest Spearman agreement with I, averaged over the three layers on seed 42,
  is chosen; seeds 43 and 44 confirm it. Baselines: cosine similarity of the filter kernels, and the importance
  product Δ(i)·Δ(j). (B) On each of seeds 43 and 44, in at least two of the three layers, the chosen edge''s
  Spearman agreement with I is at least 0.3 and higher than both baselines. (R) The chosen edge''s split-half
  reliability (even- versus odd-indexed validation images) is at least 0.8 in every layer of every network.
  GO if B and R hold: connectivity then drives redundancy-aware selection in the capacity pilot (e2).
  NO-GO otherwise: connectivity is closed as a selection signal for this project and stays an analysis
  tool, and W3 uses Taylor importance with adaptive capacity. Exploratory only: lesions with fixed weights
  (conv3 to conv6), activity flow, and the edges'' reliability other than the chosen one.'
criterion: pre_registered
verdict: NO-GO. In the deeper layers of Conv6Net, no connectivity edge predicts which pairs of filters
  can cover for each other. Partial correlation was chosen on seed 42, essentially tied with plain Pearson
  correlation (0.056 against 0.056). On the confirmation seeds it agrees with the compensated pair-lesion
  interactions at 0.03 to 0.12 (mean 0.07) across the six network-layer cells, against a pass mark of
  0.3 in at least two layers per seed. No layer passes. The edges are reliable (split-half 0.90 to 0.97),
  so check R passes, but reliability without lesion agreement is the same pattern as e1. As pre-registered,
  connectivity is closed as a selection signal for this project and stays an analysis tool; study e2 does
  not start, and W3 uses Taylor importance with adaptive capacity.
key_results:
- label: 'B: lesion agreement of the chosen edge (partial correlation), compensated, mean over conv3-conv5
    of seeds 43 and 44'
  value: 0.068
  unit: Spearman correlation
  split: val
  n_seeds: 2
  compare:
    label: pass mark
    value: 0.3
- label: 'B: best single network-layer cell for the chosen edge, compensated, seeds 43 and 44'
  value: 0.116
  unit: Spearman correlation
  split: val
  n_seeds: 2
  compare:
    label: pass mark
    value: 0.3
- label: Median cost of removing one filter once the next layer is refit, conv3-conv5, 3 seeds (exploratory)
  value: 0.0011
  unit: nats
  split: val
  n_seeds: 3
  compare:
    label: without refit
    value: 0.0133
- label: 'R: split-half reliability of partial correlation, lowest cell (conv5), 3 seeds'
  value: 0.9
  unit: correlation
  split: val
  n_seeds: 3
  compare:
    label: pass mark
    value: 0.8
evidence:
- type: table
  title: Lesion agreement of every edge and baseline, per network and layer
  caption: 'Look at the compensated rows for seeds 43 and 44. The pass mark was 0.3 in at least two of
    the three layers per seed, and no edge comes close: the best cell is 0.13. With the next layer frozen
    (fixed rows), the edges agree somewhat better (partial correlation about 0.16), but that mode was
    exploratory and is still far below the pass mark.'
  split: val
  columns:
  - key: network
    label: Network
  - key: layer
    label: Layer
  - key: method
    label: Edge
  - key: mode
    label: Next layer
  - key: value
    label: Spearman with I
  rows:
  - network: clean_s42
    layer: conv3
    method: pearson
    mode: compensated
    value: 0.06830797081008988
  - network: clean_s42
    layer: conv3
    method: partial
    mode: compensated
    value: 0.08822976020146842
  - network: clean_s42
    layer: conv3
    method: map_corr
    mode: compensated
    value: 0.08404035976604626
  - network: clean_s42
    layer: conv3
    method: kernel
    mode: compensated
    value: 0.03968849266640621
  - network: clean_s42
    layer: conv3
    method: codrive
    mode: compensated
    value: 0.0030998052064951163
  - network: clean_s42
    layer: conv3
    method: importance
    mode: compensated
    value: 0.015521313840040149
  - network: clean_s42
    layer: conv4
    method: pearson
    mode: compensated
    value: 0.0495221727217505
  - network: clean_s42
    layer: conv4
    method: partial
    mode: compensated
    value: 0.04338740462654931
  - network: clean_s42
    layer: conv4
    method: map_corr
    mode: compensated
    value: 0.0070653726674325765
  - network: clean_s42
    layer: conv4
    method: kernel
    mode: compensated
    value: 0.040877899721679205
  - network: clean_s42
    layer: conv4
    method: codrive
    mode: compensated
    value: 0.044737952325474506
  - network: clean_s42
    layer: conv4
    method: importance
    mode: compensated
    value: -0.008570228796690964
  - network: clean_s42
    layer: conv5
    method: pearson
    mode: compensated
    value: 0.050407781486182426
  - network: clean_s42
    layer: conv5
    method: partial
    mode: compensated
    value: 0.03763421869832836
  - network: clean_s42
    layer: conv5
    method: map_corr
    mode: compensated
    value: 0.04288873958911207
  - network: clean_s42
    layer: conv5
    method: kernel
    mode: compensated
    value: 0.03042480011714929
  - network: clean_s42
    layer: conv5
    method: codrive
    mode: compensated
    value: 0.06753264523581798
  - network: clean_s42
    layer: conv5
    method: importance
    mode: compensated
    value: 0.006641483629820041
  - network: clean_s42
    layer: conv3
    method: pearson
    mode: fixed
    value: 0.15427863221696284
  - network: clean_s42
    layer: conv3
    method: partial
    mode: fixed
    value: 0.16957281340907612
  - network: clean_s42
    layer: conv3
    method: map_corr
    mode: fixed
    value: 0.08756150822698074
  - network: clean_s42
    layer: conv3
    method: kernel
    mode: fixed
    value: 0.11648970721571357
  - network: clean_s42
    layer: conv3
    method: codrive
    mode: fixed
    value: 0.09369945883012237
  - network: clean_s42
    layer: conv3
    method: importance
    mode: fixed
    value: 0.094997172210616
  - network: clean_s42
    layer: conv4
    method: pearson
    mode: fixed
    value: 0.1703943559386008
  - network: clean_s42
    layer: conv4
    method: partial
    mode: fixed
    value: 0.1501964133179448
  - network: clean_s42
    layer: conv4
    method: map_corr
    mode: fixed
    value: 0.025956348762096675
  - network: clean_s42
    layer: conv4
    method: kernel
    mode: fixed
    value: 0.045189033648819016
  - network: clean_s42
    layer: conv4
    method: codrive
    mode: fixed
    value: 0.08172294330753875
  - network: clean_s42
    layer: conv4
    method: importance
    mode: fixed
    value: 0.09311848929614054
  - network: clean_s42
    layer: conv5
    method: pearson
    mode: fixed
    value: 0.09379162607906767
  - network: clean_s42
    layer: conv5
    method: partial
    mode: fixed
    value: 0.12827121846468406
  - network: clean_s42
    layer: conv5
    method: map_corr
    mode: fixed
    value: 0.027494523468698448
  - network: clean_s42
    layer: conv5
    method: kernel
    mode: fixed
    value: 0.0657027765951537
  - network: clean_s42
    layer: conv5
    method: codrive
    mode: fixed
    value: 0.1262788195972023
  - network: clean_s42
    layer: conv5
    method: importance
    mode: fixed
    value: 0.00812166938381387
  - network: clean_s42
    layer: conv6
    method: pearson
    mode: fixed
    value: 0.34846020419589635
  - network: clean_s42
    layer: conv6
    method: partial
    mode: fixed
    value: 0.22852235512010355
  - network: clean_s42
    layer: conv6
    method: map_corr
    mode: fixed
    value: 0.28756105371607993
  - network: clean_s42
    layer: conv6
    method: kernel
    mode: fixed
    value: 0.37472980471276107
  - network: clean_s42
    layer: conv6
    method: importance
    mode: fixed
    value: -0.003126064272512615
  - network: clean_s43
    layer: conv3
    method: pearson
    mode: compensated
    value: 0.06320288389994277
  - network: clean_s43
    layer: conv3
    method: partial
    mode: compensated
    value: 0.07597931027129613
  - network: clean_s43
    layer: conv3
    method: map_corr
    mode: compensated
    value: 0.07096537958605544
  - network: clean_s43
    layer: conv3
    method: kernel
    mode: compensated
    value: 0.08443533492432367
  - network: clean_s43
    layer: conv3
    method: codrive
    mode: compensated
    value: 0.06817112882692551
  - network: clean_s43
    layer: conv3
    method: importance
    mode: compensated
    value: 0.03600568803361197
  - network: clean_s43
    layer: conv4
    method: pearson
    mode: compensated
    value: 0.04664934784803001
  - network: clean_s43
    layer: conv4
    method: partial
    mode: compensated
    value: 0.03679096344664819
  - network: clean_s43
    layer: conv4
    method: map_corr
    mode: compensated
    value: 0.027443511436026666
  - network: clean_s43
    layer: conv4
    method: kernel
    mode: compensated
    value: 0.010071260936886985
  - network: clean_s43
    layer: conv4
    method: codrive
    mode: compensated
    value: 0.06930686383042965
  - network: clean_s43
    layer: conv4
    method: importance
    mode: compensated
    value: 0.023108282423458266
  - network: clean_s43
    layer: conv5
    method: pearson
    mode: compensated
    value: 0.051156395410686326
  - network: clean_s43
    layer: conv5
    method: partial
    mode: compensated
    value: 0.044767614915522495
  - network: clean_s43
    layer: conv5
    method: map_corr
    mode: compensated
    value: 0.06163629840615176
  - network: clean_s43
    layer: conv5
    method: kernel
    mode: compensated
    value: 0.05438273333189529
  - network: clean_s43
    layer: conv5
    method: codrive
    mode: compensated
    value: 0.06441023879004885
  - network: clean_s43
    layer: conv5
    method: importance
    mode: compensated
    value: 0.0047835124818917385
  - network: clean_s43
    layer: conv3
    method: pearson
    mode: fixed
    value: 0.1657584905006019
  - network: clean_s43
    layer: conv3
    method: partial
    mode: fixed
    value: 0.18688948791704402
  - network: clean_s43
    layer: conv3
    method: map_corr
    mode: fixed
    value: 0.09753475143426683
  - network: clean_s43
    layer: conv3
    method: kernel
    mode: fixed
    value: 0.10815723358424911
  - network: clean_s43
    layer: conv3
    method: codrive
    mode: fixed
    value: 0.039356943587915805
  - network: clean_s43
    layer: conv3
    method: importance
    mode: fixed
    value: 0.11800024880094288
  - network: clean_s43
    layer: conv4
    method: pearson
    mode: fixed
    value: 0.15203313780168576
  - network: clean_s43
    layer: conv4
    method: partial
    mode: fixed
    value: 0.17980865819079708
  - network: clean_s43
    layer: conv4
    method: map_corr
    mode: fixed
    value: -0.006564192840121639
  - network: clean_s43
    layer: conv4
    method: kernel
    mode: fixed
    value: 0.004160880887734887
  - network: clean_s43
    layer: conv4
    method: codrive
    mode: fixed
    value: 0.09766452540854
  - network: clean_s43
    layer: conv4
    method: importance
    mode: fixed
    value: 0.11923784163336675
  - network: clean_s43
    layer: conv5
    method: pearson
    mode: fixed
    value: 0.09919951827150096
  - network: clean_s43
    layer: conv5
    method: partial
    mode: fixed
    value: 0.16040252688763385
  - network: clean_s43
    layer: conv5
    method: map_corr
    mode: fixed
    value: 0.0224013615019193
  - network: clean_s43
    layer: conv5
    method: kernel
    mode: fixed
    value: 0.07312458064820616
  - network: clean_s43
    layer: conv5
    method: codrive
    mode: fixed
    value: 0.17840642174299842
  - network: clean_s43
    layer: conv5
    method: importance
    mode: fixed
    value: 0.09988493630512112
  - network: clean_s43
    layer: conv6
    method: pearson
    mode: fixed
    value: 0.3400330851940761
  - network: clean_s43
    layer: conv6
    method: partial
    mode: fixed
    value: 0.21206175464238358
  - network: clean_s43
    layer: conv6
    method: map_corr
    mode: fixed
    value: 0.26976490511262163
  - network: clean_s43
    layer: conv6
    method: kernel
    mode: fixed
    value: 0.3540453779061861
  - network: clean_s43
    layer: conv6
    method: importance
    mode: fixed
    value: 0.13487941953390395
  - network: clean_s44
    layer: conv3
    method: pearson
    mode: compensated
    value: 0.0961253558975343
  - network: clean_s44
    layer: conv3
    method: partial
    mode: compensated
    value: 0.11568830543593445
  - network: clean_s44
    layer: conv3
    method: map_corr
    mode: compensated
    value: 0.11030505004988027
  - network: clean_s44
    layer: conv3
    method: kernel
    mode: compensated
    value: 0.0836361402496832
  - network: clean_s44
    layer: conv3
    method: codrive
    mode: compensated
    value: 0.08044891346864894
  - network: clean_s44
    layer: conv3
    method: importance
    mode: compensated
    value: 0.018104488018685083
  - network: clean_s44
    layer: conv4
    method: pearson
    mode: compensated
    value: 0.12819713751791095
  - network: clean_s44
    layer: conv4
    method: partial
    mode: compensated
    value: 0.10694045080949936
  - network: clean_s44
    layer: conv4
    method: map_corr
    mode: compensated
    value: 0.08010816103999849
  - network: clean_s44
    layer: conv4
    method: kernel
    mode: compensated
    value: 0.06253209089863655
  - network: clean_s44
    layer: conv4
    method: codrive
    mode: compensated
    value: 0.07976532013627988
  - network: clean_s44
    layer: conv4
    method: importance
    mode: compensated
    value: -0.01416201241356774
  - network: clean_s44
    layer: conv5
    method: pearson
    mode: compensated
    value: 0.038457214631007194
  - network: clean_s44
    layer: conv5
    method: partial
    mode: compensated
    value: 0.02971848481044393
  - network: clean_s44
    layer: conv5
    method: map_corr
    mode: compensated
    value: 0.03685642366143838
  - network: clean_s44
    layer: conv5
    method: kernel
    mode: compensated
    value: 0.020916173134238544
  - network: clean_s44
    layer: conv5
    method: codrive
    mode: compensated
    value: 0.06214489425372279
  - network: clean_s44
    layer: conv5
    method: importance
    mode: compensated
    value: 0.0017970470432435318
  - network: clean_s44
    layer: conv3
    method: pearson
    mode: fixed
    value: 0.13495552046058226
  - network: clean_s44
    layer: conv3
    method: partial
    mode: fixed
    value: 0.14941344167158613
  - network: clean_s44
    layer: conv3
    method: map_corr
    mode: fixed
    value: 0.05373648107826942
  - network: clean_s44
    layer: conv3
    method: kernel
    mode: fixed
    value: 0.10449513209560868
  - network: clean_s44
    layer: conv3
    method: codrive
    mode: fixed
    value: 0.0435680884758883
  - network: clean_s44
    layer: conv3
    method: importance
    mode: fixed
    value: 0.1026956120523699
  - network: clean_s44
    layer: conv4
    method: pearson
    mode: fixed
    value: 0.1341210208911362
  - network: clean_s44
    layer: conv4
    method: partial
    mode: fixed
    value: 0.17257587066709523
  - network: clean_s44
    layer: conv4
    method: map_corr
    mode: fixed
    value: 0.016729102697964147
  - network: clean_s44
    layer: conv4
    method: kernel
    mode: fixed
    value: 0.03782297622518647
  - network: clean_s44
    layer: conv4
    method: codrive
    mode: fixed
    value: 0.07514902133706809
  - network: clean_s44
    layer: conv4
    method: importance
    mode: fixed
    value: 0.047626699990878665
  - network: clean_s44
    layer: conv5
    method: pearson
    mode: fixed
    value: 0.08832289559659105
  - network: clean_s44
    layer: conv5
    method: partial
    mode: fixed
    value: 0.1299664133391277
  - network: clean_s44
    layer: conv5
    method: map_corr
    mode: fixed
    value: 0.017521246852435605
  - network: clean_s44
    layer: conv5
    method: kernel
    mode: fixed
    value: 0.05896779310876728
  - network: clean_s44
    layer: conv5
    method: codrive
    mode: fixed
    value: 0.10966328500806591
  - network: clean_s44
    layer: conv5
    method: importance
    mode: fixed
    value: -0.004336086495154399
  - network: clean_s44
    layer: conv6
    method: pearson
    mode: fixed
    value: 0.33519538045325403
  - network: clean_s44
    layer: conv6
    method: partial
    mode: fixed
    value: 0.21475070992638234
  - network: clean_s44
    layer: conv6
    method: map_corr
    mode: fixed
    value: 0.28558693220514997
  - network: clean_s44
    layer: conv6
    method: kernel
    mode: fixed
    value: 0.3568345417851257
  - network: clean_s44
    layer: conv6
    method: importance
    mode: fixed
    value: 0.022299344251672473
  data: ../data/e1b-deeper-network/evidence-01-lesion-agreement-of-every-edge-and-baseline-per-.csv
  source_url: https://github.com/NeuroPulse-Co/eAFC/blob/main/studies/e1b-deeper-network/results/e1b_results.csv
runs:
- id: 20261209-1549-server-e1b
  started: '2026-12-09T15:49:41+05:30'
  host: server
  seed: null
  commit: 98fb60d
  exit_code: 0
  backfilled: false
code_url: https://github.com/NeuroPulse-Co/eAFC/tree/main/studies/e1b-deeper-network
---

<!-- Generated by record.py promote from studies/e1b-deeper-network/study.yaml and FINDINGS.md. Edit those files, not this one. -->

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
