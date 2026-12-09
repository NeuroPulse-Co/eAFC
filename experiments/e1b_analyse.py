"""
e1b_analyse.py – the pre-registered verdict of study e1b-deeper-network (see its study.yaml).

  selection   of the four candidate edges (pearson, partial, map_corr, codrive), the one with the highest mean
              lesion agreement over the compensated layers on the selection network (clean_s42) is chosen
  B lesions   on every confirmation network, in at least 2 of the 3 compensated layers, the chosen edge's Spearman
              agreement with the pair interactions is ≥ 0.3 and higher than both baselines (kernel cosine, and the
              importance product Δi·Δj)
  R reliable  the chosen edge's split-half reliability is ≥ 0.8 in every compensated layer of every network
  GO          B and R
"""

import argparse
import json
from pathlib import Path

from e1_analyse import get, load

AGREEMENT_MIN = 0.3
RELIABILITY_MIN = 0.8
LAYERS_NEEDED = 2
CANDIDATES = ("pearson", "partial", "map_corr", "codrive")
BASELINES = ("kernel", "importance")


def verdict(rows, select, layers):
    nets = sorted({r["network"] for r in rows})
    confirm = [n for n in nets if n != select]
    agree = lambda n, c, m: get(rows, n, c, "lesion_agreement", m, "compensated")     # noqa: E731
    sel = {m: sum(agree(select, c, m) for c in layers) / len(layers) for m in CANDIDATES}
    chosen = max(CANDIDATES, key=sel.get)

    B = {n: {c: dict(chosen=agree(n, c, chosen), **{b: agree(n, c, b) for b in BASELINES}) for c in layers}
         for n in nets}
    ok = {n: {c: (v["chosen"] >= AGREEMENT_MIN and all(v["chosen"] > v[b] for b in BASELINES))
              for c, v in B[n].items()} for n in nets}
    B_pass = bool(confirm) and all(sum(ok[n].values()) >= LAYERS_NEEDED for n in confirm)

    R = {n: {c: get(rows, n, c, "reliability", chosen, "split_half") for c in layers} for n in nets}
    R_pass = all(v >= RELIABILITY_MIN for n in nets for v in R[n].values())
    return dict(select_network=select, confirm_networks=confirm, layers=layers, chosen_edge=chosen,
                selection_mean_agreement=sel,
                B_lesions=dict(passed=B_pass, threshold=AGREEMENT_MIN, layers_needed=LAYERS_NEEDED,
                               values=B, layer_pass=ok),
                R_reliability=dict(passed=R_pass, threshold=RELIABILITY_MIN, values=R),
                go=bool(B_pass and R_pass))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("results", nargs="+")
    p.add_argument("--select", default="clean_s42")
    p.add_argument("--layers", default="conv3,conv4,conv5")
    p.add_argument("--out", default=None)
    a = p.parse_args()
    v = verdict(load(a.results), a.select, a.layers.split(","))
    print(json.dumps(v, indent=1))
    if a.out:
        Path(a.out).mkdir(parents=True, exist_ok=True)
        (Path(a.out) / "verdict.json").write_text(json.dumps(v, indent=1))


if __name__ == "__main__":
    main()
