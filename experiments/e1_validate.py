"""
e1_validate.py – study e1-validation, one trained network: does eAFC describe the network well enough to trust?

For one dense Conv2Net checkpoint (clean protocol; validation images only, the test set is never read):

  edges        within-layer maps for conv1 and conv2 on all 5,000 validation images:
                 pearson   Pearson correlation of pooled activations (plain FC, baseline)
                 partial   Ledoit-Wolf partial correlation of pooled activations (eAFC candidate)
                 map_corr  correlation of whole spatial maps (eAFC candidate)
                 kernel    cosine similarity of filter kernels (weights-only baseline)
               plus the exact between-layer contributions conv1 → conv2 and conv2 → logits (descriptive)
  reliability  each map on the even- vs odd-indexed half of the validation images
  activity     activity flow, Pearson vs partial, fit on one half and tested on the other (both directions)
  lesions      every single and pair knockout:
                 conv1 compensated   (primary ground truth: the next conv is refit by least squares)
                 conv1 fixed, conv2 fixed (exploratory)
  agreement    Spearman between each map and the pair interactions I_ij
  null         an untrained network with BatchNorm recalibrated: reliability and activity flow (exploratory)

Writes to --out (default $NP_RUN_DIR, else $AFCP_OUTPUTS/e1/<tag>): results.csv (one row per number), edges.npz,
lesions.npz. e1_analyse.py turns three networks' results into the pre-registered verdict.
"""

import argparse
import csv
import os
import time
from pathlib import Path

import numpy as np
import torch

from afcprune import config as C, data, fidelity, models, protocol, recovery
from eafc import edges, lesion, validate

FIELDS = ["network", "layer", "check", "method", "mode", "value"]
CANDIDATES = ("partial", "map_corr")
BASELINES = ("pearson", "kernel")


def parse():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--dense", required=True, help="dense Conv2Net state_dict (.pth)")
    p.add_argument("--tag", required=True, help="network name used in results, e.g. clean_s42")
    p.add_argument("--out", default=None)
    p.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    p.add_argument("--backend", default=C.AUGMENT_BACKEND)
    p.add_argument("--comp-batches", type=int, default=8, help="train batches (of 250) for each LS compensation")
    p.add_argument("--null-seed", type=int, default=0)
    p.add_argument("--skip", default="", help="comma list of parts to skip: lesions,null (for quick checks)")
    return p.parse_args()


def maps(model, X, loader, convs):
    out = {}
    mom = edges.map_moments(model, loader, convs)
    for c in convs:
        out[c] = dict(pearson=edges.pearson(X[c]), partial=edges.partial(X[c]),
                      map_corr=edges.map_corr(mom[c]), kernel=edges.kernel_cosine(getattr(model, c).weight))
    return out


def main():
    a = parse()
    skip = set(filter(None, a.skip.split(",")))
    device = torch.device(a.device)
    out = Path(a.out or os.environ.get("NP_RUN_DIR") or C.OUTPUTS_DIR / "e1" / a.tag)
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    add = lambda layer, check, method, mode, v: rows.append(dict(           # noqa: E731
        network=a.tag, layer=layer, check=check, method=method, mode=mode, value=float(v)))
    t0 = time.time()
    log = lambda *s: print(f"[{a.tag} {time.time() - t0:6.0f}s]", *s, flush=True)  # noqa: E731

    splits = protocol.get_splits("clean")                 # clean: val is held out from training; test untouched
    val_split, train_split = splits.val, splits.train
    halves = [val_split.subset(np.arange(k, len(val_split), 2), f"val{k}") for k in (0, 1)]
    L = lambda s, bs: data.loader(s, bs, False, device, a.backend, C.SEED)    # noqa: E731
    val, train = L(val_split, 1000), L(train_split, 250)
    half_loaders = [L(h, 1000) for h in halves]

    dense = models.build("conv2net").to(device)
    dense.load_state_dict(torch.load(a.dense, map_location=device, weights_only=True))
    dense.eval()
    convs = [c for c, _, _ in dense.CONV_SEQ]

    # ── edges on all validation images ──
    X, labels, preds = fidelity.collect(dense, val, layers=tuple(convs))
    add("all", "val_accuracy", "dense", "-", 100.0 * (preds == labels).mean())
    M = maps(dense, X, val, convs)
    ec = edges.contribution(dense, val)
    contrib, bias, _, lab = edges.head_contributions(dense, val)
    np.savez_compressed(out / "edges.npz",
                        **{f"{c}__{k}": v for c in convs for k, v in M[c].items()},
                        ec_conv1_conv2=ec[("conv1", "conv2")],
                        head_mean_contrib=contrib.mean(0), head_mean_abs_contrib=np.abs(contrib).mean(0))
    log("edges done")

    # ── reliability and activity flow on the two halves ──
    Xh = [fidelity.collect(dense, hl, layers=tuple(convs))[0] for hl in half_loaders]
    Mh = [maps(dense, Xh[k], half_loaders[k], convs) for k in (0, 1)]
    for c in convs:
        for meth in CANDIDATES + ("pearson",):
            add(c, "reliability", meth, "split_half", validate.split_half(Mh[0][c][meth], Mh[1][c][meth]))
        for meth in ("pearson", "partial"):
            r = np.mean([validate.activity_flow(Xh[k][c], Xh[1 - k][c], meth)[0] for k in (0, 1)])
            add(c, "activity_flow", meth, "held_out_r", r)
    log("reliability + activity flow done")

    # ── lesions ──
    if "lesions" not in skip:
        les = {}
        les["conv2_fixed"] = lesion.head_lesions(contrib, bias, lab)
        les["conv1_fixed"] = lesion.forward_lesions(dense, "conv1", val, "fixed", log=log)
        les["conv1_compensated"] = lesion.forward_lesions(dense, "conv1", val, "compensated", train,
                                                          a.comp_batches, log=log)
        save = {}
        for key, (L0, single, pair) in les.items():
            layer, mode = key.split("_")
            I = lesion.interactions(single, pair)
            save.update({f"{key}__L0": L0, f"{key}__single": single, f"{key}__pair": pair, f"{key}__I": I})
            for meth in CANDIDATES + BASELINES:
                add(layer, "lesion_agreement", meth, mode, validate.lesion_agreement(M[layer][meth], I))
            add(layer, "lesion_L0", "-", mode, L0)
            add(layer, "mean_interaction", "-", mode, lesion.interactions(single, pair)[np.triu_indices(len(single), 1)].mean())
            for meth in CANDIDATES:                          # exploratory: modules
                mod = validate.modules(M[layer][meth])
                same = (mod[:, None] == mod[None, :])[np.triu_indices(len(mod), 1)]
                iu = I[np.triu_indices(len(mod), 1)]
                add(layer, "modules_n", meth, mode, len(set(mod)))
                add(layer, "I_within_module", meth, mode, iu[same].mean() if same.any() else np.nan)
                add(layer, "I_across_module", meth, mode, iu[~same].mean() if (~same).any() else np.nan)
        np.savez_compressed(out / "lesions.npz", **save)
        log("lesions done")

    # ── untrained null (exploratory) ──
    if "null" not in skip:
        torch.manual_seed(a.null_seed)
        null = models.build("conv2net").to(device)
        recovery.bn_recalibrate(null, L(train_split, 250), C.BN_RECAL_BATCHES)
        Xn = [fidelity.collect(null, hl, layers=tuple(convs))[0] for hl in half_loaders]
        Mn = [maps(null, Xn[k], half_loaders[k], convs) for k in (0, 1)]
        for c in convs:
            for meth in CANDIDATES + ("pearson",):
                add(c, "null_reliability", meth, "split_half", validate.split_half(Mn[0][c][meth], Mn[1][c][meth]))
            for meth in ("pearson", "partial"):
                r = np.mean([validate.activity_flow(Xn[k][c], Xn[1 - k][c], meth)[0] for k in (0, 1)])
                add(c, "null_activity_flow", meth, "held_out_r", r)
        log("null done")

    with open(out / "results.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader(); w.writerows(rows)
    log(f"wrote {out / 'results.csv'} ({len(rows)} rows)")


if __name__ == "__main__":
    main()
