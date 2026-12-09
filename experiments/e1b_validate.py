"""
e1b_validate.py – study e1b-deeper-network, one trained network: do connectivity edges predict which pairs of
filters cover for each other, in the deeper layers of a larger network?

Follow-up to e1-validation, which failed on Conv2Net, where conv1 turned out to be so redundant that removals cost
almost nothing. Here: Conv6Net (clean protocol), validation images only, test set never read.

  edges        for every tested layer, on all 5,000 validation images:
                 pearson   Pearson correlation of pooled activations
                 partial   Ledoit-Wolf partial correlation of pooled activations
                 map_corr  correlation of whole spatial maps
                 codrive   pearson × cosine of the two filters' exact contributions to the next layer (eAFC's
                           functional × effective edge)
                 kernel    cosine of filter kernels (weights-only baseline)
  reliability  every edge on even- vs odd-indexed validation images
  lesions      every single and pair knockout of each --comp-layers layer with the next conv refit by least squares
               (primary), and of each --fixed-layers layer with weights unchanged (exploratory)
  agreement    Spearman between each edge, and the importance baseline Δi·Δj (both filters individually costly),
               and the pair interactions I_ij
  activity     activity flow, Pearson vs partial (exploratory)

Long run: each layer/mode's lesions are saved to lesions_<layer>_<mode>.npz as soon as they finish and reused on a
re-run, so an interrupted run resumes where it stopped.
"""

import argparse
import csv
import os
import time
from pathlib import Path

import numpy as np
import torch

from afcprune import config as C, data, fidelity, models, protocol
from eafc import edges, lesion, validate

FIELDS = ["network", "layer", "check", "method", "mode", "value"]
CANDIDATES = ("pearson", "partial", "map_corr", "codrive")


def parse():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--dense", required=True)
    p.add_argument("--tag", required=True)
    p.add_argument("--model", default="conv6net")
    p.add_argument("--comp-layers", default="conv3,conv4,conv5")
    p.add_argument("--fixed-layers", default="conv3,conv4,conv5,conv6")
    p.add_argument("--out", default=None)
    p.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    p.add_argument("--backend", default=C.AUGMENT_BACKEND)
    p.add_argument("--comp-batches", type=int, default=8)
    p.add_argument("--skip", default="", help="comma list: lesions (for quick checks)")
    return p.parse_args()


def edge_maps(model, X, loader, layers):
    nxt = {c: n for c, _, n in model.CONV_SEQ}
    ec = edges.contribution(model, loader)
    mom = edges.map_moments(model, loader, layers)
    out = {}
    for c in layers:
        R = edges.pearson(X[c])
        out[c] = dict(pearson=R, partial=edges.partial(X[c]), map_corr=edges.map_corr(mom[c]),
                      kernel=edges.kernel_cosine(getattr(model, c).weight))
        if nxt[c] is not None:
            out[c]["codrive"] = edges.codrive(R, ec[(c, nxt[c])])
    return out


def main():
    a = parse()
    skip = set(filter(None, a.skip.split(",")))
    device = torch.device(a.device)
    out = Path(a.out or os.environ.get("NP_RUN_DIR") or C.OUTPUTS_DIR / "e1b" / a.tag)
    out.mkdir(parents=True, exist_ok=True)
    comp = [c for c in a.comp_layers.split(",") if c]
    fixed = [c for c in a.fixed_layers.split(",") if c]
    layers = sorted(set(comp + fixed), key=lambda c: int(c[4:]))
    rows = []
    add = lambda layer, check, method, mode, v: rows.append(dict(           # noqa: E731
        network=a.tag, layer=layer, check=check, method=method, mode=mode, value=float(v)))
    t0 = time.time()
    log = lambda *s: print(f"[{a.tag} {time.time() - t0:7.0f}s]", *s, flush=True)  # noqa: E731

    splits = protocol.get_splits("clean")
    val_split, train_split = splits.val, splits.train
    halves = [val_split.subset(np.arange(k, len(val_split), 2), f"val{k}") for k in (0, 1)]
    L = lambda s, bs: data.loader(s, bs, False, device, a.backend, C.SEED)    # noqa: E731
    val, train = L(val_split, 1000), L(train_split, 250)
    half_loaders = [L(h, 1000) for h in halves]

    dense = models.build(a.model).to(device)
    dense.load_state_dict(torch.load(a.dense, map_location=device, weights_only=True))
    dense.eval()

    X, labels, preds = fidelity.collect(dense, val, layers=tuple(layers))
    add("all", "val_accuracy", "dense", "-", 100.0 * (preds == labels).mean())
    M = edge_maps(dense, X, val, layers)
    np.savez_compressed(out / "edges.npz", **{f"{c}__{k}": v for c in layers for k, v in M[c].items()})
    log("edges done")

    Xh = [fidelity.collect(dense, hl, layers=tuple(layers))[0] for hl in half_loaders]
    Mh = [edge_maps(dense, Xh[k], half_loaders[k], layers) for k in (0, 1)]
    for c in layers:
        for meth in M[c]:
            if meth != "kernel":
                add(c, "reliability", meth, "split_half", validate.split_half(Mh[0][c][meth], Mh[1][c][meth]))
        for meth in ("pearson", "partial"):
            r = np.mean([validate.activity_flow(Xh[k][c], Xh[1 - k][c], meth)[0] for k in (0, 1)])
            add(c, "activity_flow", meth, "held_out_r", r)
    log("reliability + activity flow done")

    if "lesions" not in skip:
        jobs = [(c, "compensated") for c in comp] + [(c, "fixed") for c in fixed]
        for c, mode in jobs:
            f = out / f"lesions_{c}_{mode}.npz"
            if f.exists():
                z = np.load(f); L0, single, pair = float(z["L0"]), z["single"], z["pair"]
                log(f"{c} {mode}: reused {f.name}")
            else:
                L0, single, pair = lesion.forward_lesions(dense, c, val, mode, train, a.comp_batches, log=log)
                np.savez_compressed(f, L0=L0, single=single, pair=pair)
                log(f"{c} {mode}: done")
            I = lesion.interactions(single, pair)
            iu = np.triu_indices(len(single), 1)
            for meth, R in M[c].items():
                add(c, "lesion_agreement", meth, mode, validate.lesion_agreement(R, I))
            add(c, "lesion_agreement", "importance", mode,
                validate.lesion_agreement(np.outer(single, single), I))
            add(c, "lesion_L0", "-", mode, L0)
            add(c, "single_median", "-", mode, np.median(single))
            add(c, "interaction_median", "-", mode, np.median(I[iu]))
            add(c, "interaction_p95", "-", mode, np.percentile(I[iu], 95))

    with open(out / "results.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS)
        w.writeheader(); w.writerows(rows)
    log(f"wrote {out / 'results.csv'} ({len(rows)} rows)")


if __name__ == "__main__":
    main()
