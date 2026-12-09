"""
lesion.py – the ground truth eAFC is judged against: what removing filters actually costs.

A lesion removes a set S of one layer's filters by zeroing their input to the next layer (afcprune.surgery.masked,
which computes the same function as physically pruning them).

    Δ(S)   = validation cross-entropy with S removed − validation cross-entropy of the intact network
    I_ij   = Δ({i, j}) − Δ({i}) − Δ({j})          pair interaction

I_ij > 0 means losing both filters costs more than the two single losses added up: each was covering for the other,
which is what "redundant" should mean.

Modes
  fixed        all other weights unchanged
  compensated  the next conv's weights are refit by least squares so that its pre-BatchNorm output reproduces the
               dense network's (afcprune.recovery.ls_compensate). If another filter can stand in for a removed one,
               the refit finds it. Defined for filters that feed a next conv, i.e. not the last conv. The intact
               reference goes through the same refit with nothing removed, so Δ measures the removal only.

For the last conv in fixed mode no forward pass is needed: the head output is linear in each filter's contribution
(edges.head_contributions), so head_lesions computes every single and pair lesion exactly from those.
"""

import itertools

import numpy as np
import torch
import torch.nn.functional as F

from afcprune import recovery, surgery


def ce(logits, labels):
    """Mean cross-entropy of numpy or torch logits."""
    return float(F.cross_entropy(torch.as_tensor(logits, dtype=torch.float64), torch.as_tensor(labels)))


def interactions(single, pair):
    """I (C, C) from single Δ (C,) and pair Δ (C, C); diagonal 0."""
    I = pair - single[:, None] - single[None, :]
    np.fill_diagonal(I, 0.0)
    return I


def head_lesions(contrib, bias, labels):
    """Exact fixed-mode lesions of the last conv. Returns (L0, single Δ (C,), pair Δ (C, C))."""
    logits = contrib.sum(1) + bias
    L0 = ce(logits, labels)
    C = contrib.shape[1]
    single = np.array([ce(logits - contrib[:, i], labels) - L0 for i in range(C)])
    pair = np.zeros((C, C))
    for i, j in itertools.combinations(range(C), 2):
        pair[i, j] = pair[j, i] = ce(logits - contrib[:, i] - contrib[:, j], labels) - L0
    return L0, single, pair


@torch.no_grad()
def val_loss(model, loader):
    model.eval()
    tot, n = 0.0, 0
    for x, y in loader:
        tot += float(F.cross_entropy(model(x).double(), y, reduction="sum")); n += len(y)
    return tot / n


def _keep(model, conv, removed):
    keep = {c: np.ones(getattr(model, c).out_channels, bool) for c, _, _ in model.CONV_SEQ}
    keep[conv][list(removed)] = False
    return keep


def lesion_loss(model, conv, removed, val, mode="fixed", train=None, n_batches=8):
    """Validation loss after removing filters `removed` of layer `conv` (see module docstring for `mode`)."""
    keep = _keep(model, conv, removed)
    if mode == "fixed":
        return val_loss(surgery.masked(model, keep), val)
    if mode == "compensated":
        link = [t for t in model.CONV_SEQ if t[0] == conv][0]
        if link[2] is None:
            raise ValueError("compensated lesions need a next conv; use fixed mode for the last conv")
        pruned = surgery.prune(model, keep).eval()
        # Refit only the conv right after the lesioned layer: every other layer is untouched, so ls_compensate
        # (which walks CONV_SEQ) is given a one-link sequence on this copy. For Conv2Net this is identical.
        pruned.CONV_SEQ = [link]
        recovery.ls_compensate(model, pruned, keep, train, n_batches)
        return val_loss(pruned, val)
    raise ValueError(mode)


def head_is_linear_after_last_conv(model):
    """True when the last conv feeds the output layer directly (Conv2Net), so head_lesions is exact."""
    return list(model.FC_LAYERS) == [model.FC_AFTER_CONV]


def forward_lesions(model, conv, val, mode="fixed", train=None, n_batches=8, log=lambda *_: None):
    """All single and pair lesions of layer `conv` by forward passes. Returns (L0, single Δ (C,), pair Δ (C, C))."""
    C = getattr(model, conv).out_channels
    f = lambda S: lesion_loss(model, conv, S, val, mode, train, n_batches)     # noqa: E731
    L0 = f(())
    single = np.array([f((i,)) - L0 for i in range(C)])
    pair = np.zeros((C, C))
    for k, (i, j) in enumerate(itertools.combinations(range(C), 2)):
        pair[i, j] = pair[j, i] = f((i, j)) - L0
        if k % 100 == 0:
            log(f"  {conv} {mode}: pair {k}/{C * (C - 1) // 2}")
    return L0, single, pair
