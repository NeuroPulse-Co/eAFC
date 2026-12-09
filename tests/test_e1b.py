import sys
from pathlib import Path

import numpy as np
import torch

from eafc import edges, lesion
from conftest import batches

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "experiments"))


def conv6():
    from afcprune import models
    torch.manual_seed(0)
    m = models.build("conv6net")
    with torch.no_grad():
        for _, bn, _ in m.CONV_SEQ:
            b = getattr(m, bn)
            b.weight.uniform_(0.5, 1.5); b.bias.uniform_(-0.2, 0.2); b.running_var.uniform_(0.5, 2.0)
    return m.eval()


def test_compensation_refits_only_the_next_conv():
    m = conv6()
    train, val = batches(2, bs=8, seed=2), batches(1, bs=8, seed=3)
    keep = lesion._keep(m, "conv3", (0, 1))
    from afcprune import surgery
    pruned = surgery.prune(m, keep).eval()
    before = {k: v.clone() for k, v in pruned.state_dict().items()}
    pruned.CONV_SEQ = [t for t in m.CONV_SEQ if t[0] == "conv3"]
    from afcprune import recovery
    recovery.ls_compensate(m, pruned, keep, train, 2)
    changed = {k.split(".")[0] for k, v in pruned.state_dict().items() if not torch.equal(v, before[k])}
    assert changed == {"conv4"}
    assert type(m).CONV_SEQ[0][0] == "conv1" and len(type(m).CONV_SEQ) == 6     # class attribute untouched
    assert np.isfinite(lesion.lesion_loss(m, "conv3", (0, 1), val, "compensated", train, 2))


def test_last_conv_head_check():
    from afcprune import models
    assert lesion.head_is_linear_after_last_conv(models.build("conv2net"))
    assert not lesion.head_is_linear_after_last_conv(models.build("conv6net"))


def test_codrive():
    R = np.array([[0, 0.9, 0.9], [0.9, 0, 0.9], [0.9, 0.9, 0]])
    ec = np.array([[1.0, 0.0], [2.0, 0.0], [0.0, 1.0]])
    D = edges.codrive(R, ec)
    assert np.isclose(D[0, 1], 0.9) and np.isclose(D[0, 2], 0.0) and D[0, 0] == 0


def test_contribution_works_through_pooling():
    m = conv6()
    ec = edges.contribution(m, batches(1, bs=4))
    assert ec[("conv2", "conv3")].shape == (32, 64) and ec[("conv5", "conv6")].shape == (128, 128)


def _rows(net, values):
    rows = []
    for layer, d in values.items():
        for meth, v in d.items():
            rows.append(dict(network=net, layer=layer, check="lesion_agreement", method=meth, mode="compensated",
                             value=v))
        for meth in ("pearson", "partial", "map_corr", "codrive"):
            rows.append(dict(network=net, layer=layer, check="reliability", method=meth, mode="split_half",
                             value=0.9))
    return rows


def test_e1b_verdict_rules():
    import e1b_analyse as A
    good = dict(pearson=0.2, partial=0.1, map_corr=0.1, codrive=0.4, kernel=0.0, importance=0.1)
    weak = dict(good, codrive=0.25)
    rows = (_rows("clean_s42", {c: good for c in ("conv3", "conv4", "conv5")})
            + _rows("clean_s43", {"conv3": good, "conv4": good, "conv5": weak})
            + _rows("clean_s44", {"conv3": good, "conv4": weak, "conv5": good}))
    v = A.verdict(rows, "clean_s42", ["conv3", "conv4", "conv5"])
    assert v["chosen_edge"] == "codrive" and v["go"]
    rows = (_rows("clean_s42", {c: good for c in ("conv3", "conv4", "conv5")})
            + _rows("clean_s43", {"conv3": good, "conv4": weak, "conv5": weak})
            + _rows("clean_s44", {c: good for c in ("conv3", "conv4", "conv5")}))
    assert not A.verdict(rows, "clean_s42", ["conv3", "conv4", "conv5"])["go"]
    beaten = dict(good, importance=0.5)
    rows = (_rows("clean_s42", {c: good for c in ("conv3", "conv4", "conv5")})
            + _rows("clean_s43", {c: beaten for c in ("conv3", "conv4", "conv5")})
            + _rows("clean_s44", {c: good for c in ("conv3", "conv4", "conv5")}))
    assert not A.verdict(rows, "clean_s42", ["conv3", "conv4", "conv5"])["go"]
