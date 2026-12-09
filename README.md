# eAFC: effective artificial functional connectivity

Our checks of the ASF-S paper showed that its Artificial Functional Connectivity (AFC) has two problems. It is a
correlation between the ten output units only, and it chose filters no better than simple scores. This repository
builds our replacement, **effective AFC (eAFC)**, using ideas from network neuroscience. eAFC is a map over every
hidden filter. It records three things for each task: how much each filter drives the filters after it (computed
exactly), which filters in the same layer carry the same information, and which groups of filters work together.
We hold eAFC to the standard neuroscience uses for brain connectivity maps. It must predict held-out activity and
the damage done by lesions before we let it decide what a network keeps, shares and freezes in continual learning.

Part of **NeuroPulse**, a final-year research project on structure-function-aware pruning for
continual learning. Project site: https://neuropulse-co.github.io · Organisation: https://github.com/NeuroPulse-Co

**Workstream:** W6 Effective AFC (see [workstreams](https://github.com/NeuroPulse-Co/.github/blob/main/standards/workstreams.yaml))

## Studies

| Study | Question | Status | Owner |
|---|---|---|---|
| [`e1-validation`](studies/e1-validation/) | Is eAFC a trustworthy map: does it predict held-out activity, and which filter pairs can cover for each other? | closed-negative | Dewmina Wijekoon |
| `e2-capacity-pilot` | Does eAFC give each task the same accuracy with less of the network? | not started (e1 was NO-GO) | — |

## Package

| Module | What it does |
|---|---|
| `eafc/edges.py` | exact between-layer contributions; within-layer Pearson, partial and spatial-map correlation; kernel cosine |
| `eafc/lesion.py` | single and pair filter knockouts, with fixed weights or with least-squares compensation of the next layer |
| `eafc/validate.py` | activity flow, split-half reliability, lesion agreement, modules |

eAFC builds on [AFC-Prune](https://github.com/NeuroPulse-Co/AFC-Prune) (`afcprune`): models, data splits, the
test-set guard, surgery and recovery come from there.

## How to run

```bash
# setup (torch first, matching the GPU driver)
python -m venv .venv && .venv/bin/pip install -e ../AFC-Prune -e '.[test]'
.venv/bin/python -m pytest              # CPU, seconds

# a recorded run of e1 on the server (writes run.yaml + console.log under the outputs dir)
python3 tools/record.py run e1-validation --tag e1 --outputs-dir ~/eafc_outputs/e1 -- experiments/run_e1.sh
```

## How we keep records

We follow the [NeuroPulse record standard](https://github.com/NeuroPulse-Co/.github/blob/main/standards/RECORDS.md):
each study in `studies/<id>/` has a `study.yaml`, a `LOG.md` and one `runs/<run-id>/run.yaml` per run;
`showcase/` holds the curated pages the project website publishes. `uv run tools/record.py check`
validates everything and also runs in CI.
