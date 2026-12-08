"""
e1_analyse.py – the pre-registered verdict of study e1-validation (see studies/e1-validation/study.yaml).

Reads results.csv of every network and applies the criteria exactly as written before any result existed:

  selection    the eAFC within-layer edge (partial or map_corr) with the higher lesion agreement on conv1,
               compensated mode, on the selection network (clean_s42) is chosen; the others confirm it
  A activity   on every network and both layers, partial-correlation activity flow beats Pearson (mean held-out r)
  R reliable   the chosen edge's split-half reliability is ≥ 0.8 on every network and both layers
  B lesions    on every confirmation network: the chosen edge's Spearman agreement with the conv1 compensated pair
               interactions is ≥ 0.3, and higher than both Pearson FC's and kernel cosine's
  GO           A and R and B

Usage: python experiments/e1_analyse.py results/clean_s42/results.csv results/clean_s43/results.csv ... \
           --select clean_s42 --out studies/e1-validation/results
"""

import argparse
import csv
import json
from pathlib import Path

RELIABILITY_MIN = 0.8
AGREEMENT_MIN = 0.3
CANDIDATES = ("partial", "map_corr")


def load(paths):
    rows = []
    for p in paths:
        with open(p) as f:
            rows += [dict(r, value=float(r["value"])) for r in csv.DictReader(f)]
    return rows


def get(rows, network, layer, check, method, mode):
    v = [r["value"] for r in rows if (r["network"], r["layer"], r["check"], r["method"], r["mode"]) ==
         (network, layer, check, method, mode)]
    if len(v) != 1:
        raise KeyError(f"{network} {layer} {check} {method} {mode}: {len(v)} rows")
    return v[0]


def verdict(rows, select):
    nets = sorted({r["network"] for r in rows})
    if select not in nets:
        raise ValueError(f"selection network {select} not in {nets}")
    confirm = [n for n in nets if n != select]
    agree = lambda n, m: get(rows, n, "conv1", "lesion_agreement", m, "compensated")   # noqa: E731
    chosen = max(CANDIDATES, key=lambda m: agree(select, m))

    A = {n: {c: dict(partial=get(rows, n, c, "activity_flow", "partial", "held_out_r"),
                     pearson=get(rows, n, c, "activity_flow", "pearson", "held_out_r"))
             for c in ("conv1", "conv2")} for n in nets}
    A_pass = all(v["partial"] > v["pearson"] for n in nets for v in A[n].values())

    R = {n: {c: get(rows, n, c, "reliability", chosen, "split_half") for c in ("conv1", "conv2")} for n in nets}
    R_pass = all(v >= RELIABILITY_MIN for n in nets for v in R[n].values())

    B = {n: dict(chosen=agree(n, chosen), pearson=agree(n, "pearson"), kernel=agree(n, "kernel")) for n in nets}
    B_pass = bool(confirm) and all(B[n]["chosen"] >= AGREEMENT_MIN and B[n]["chosen"] > B[n]["pearson"]
                                   and B[n]["chosen"] > B[n]["kernel"] for n in confirm)
    return dict(select_network=select, confirm_networks=confirm, chosen_edge=chosen,
                selection_agreement={m: agree(select, m) for m in CANDIDATES},
                A_activity_flow=dict(passed=A_pass, values=A),
                R_reliability=dict(passed=R_pass, threshold=RELIABILITY_MIN, values=R),
                B_lesions=dict(passed=B_pass, threshold=AGREEMENT_MIN, values=B),
                go=bool(A_pass and R_pass and B_pass))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("results", nargs="+")
    p.add_argument("--select", default="clean_s42")
    p.add_argument("--out", default=None)
    a = p.parse_args()
    v = verdict(load(a.results), a.select)
    print(json.dumps(v, indent=1))
    if a.out:
        Path(a.out).mkdir(parents=True, exist_ok=True)
        (Path(a.out) / "verdict.json").write_text(json.dumps(v, indent=1))


if __name__ == "__main__":
    main()
