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
