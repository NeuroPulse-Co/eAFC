import numpy as np
import torch

from eafc import edges, lesion, validate
from conftest import batches


def test_head_lesions_match_forward_lesions(net, loader):
    contrib, bias, _, labels = edges.head_contributions(net, loader)
    L0, single, pair = lesion.head_lesions(contrib, bias, labels)
    assert np.isclose(L0, lesion.val_loss(net, loader), atol=1e-5)
    for i in (0, 5):
        assert np.isclose(single[i], lesion.lesion_loss(net, "conv2", (i,), loader) - L0, atol=1e-5)
    assert np.isclose(pair[3, 7], lesion.lesion_loss(net, "conv2", (3, 7), loader) - L0, atol=1e-5)
    assert np.allclose(pair, pair.T)


def test_interactions_definition():
    single = np.array([1.0, 2.0, 0.5])
    pair = np.array([[0, 4.0, 1.5], [4.0, 0, 2.5], [1.5, 2.5, 0]])
    I = lesion.interactions(single, pair)
    assert I[0, 1] == 1.0 and I[0, 2] == 0.0 and I[1, 2] == 0.0 and I[1, 1] == 0.0


def test_compensation_finds_a_duplicate_filter(net):
    """Filter 1 duplicates filter 0. With least-squares compensation, removing either alone costs ~nothing, removing
    both costs something: a positive interaction, i.e. redundancy."""
    with torch.no_grad():
        net.conv1.weight[1] = net.conv1.weight[0]; net.conv1.bias[1] = net.conv1.bias[0]
        for k in ("weight", "bias", "running_mean", "running_var"):
            getattr(net.bn1, k)[1] = getattr(net.bn1, k)[0]
    train, val = batches(4, bs=16, seed=2), batches(2, bs=16, seed=3)
    f = lambda S: lesion.lesion_loss(net, "conv1", S, val, "compensated", train, n_batches=4)  # noqa: E731
    L0 = f(())
    d0, d1, d01 = f((0,)) - L0, f((1,)) - L0, f((0, 1)) - L0
    assert abs(d0) < 1e-3 and abs(d1) < 1e-3
    assert d01 - d0 - d1 > 10 * max(abs(d0), abs(d1), 1e-6)


def test_compensated_rejects_last_conv(net, loader):
    try:
        lesion.lesion_loss(net, "conv2", (0,), loader, "compensated", loader)
    except ValueError:
        return
    raise AssertionError("expected ValueError")


def test_activity_flow_prefers_partial_on_sparse_structure():
    """Units driven by a few others: multiple-regression FC predicts held-out activity better than Pearson FC."""
    rng = np.random.default_rng(0)
    n, k = 6000, 12
    S = rng.standard_normal((n, 4))
    X = np.c_[S, S @ rng.standard_normal((4, k - 4)) + 0.3 * rng.standard_normal((n, k - 4))]
    r_p, _ = validate.activity_flow(X[:3000], X[3000:], "pearson")
    r_q, per = validate.activity_flow(X[:3000], X[3000:], "partial")
    assert r_q > r_p and np.isfinite(per).all()


def test_split_half_and_agreement():
    rng = np.random.default_rng(0)
    A = rng.standard_normal((10, 10)); A = A + A.T
    assert np.isclose(validate.split_half(A, A), 1.0)
    assert np.isclose(validate.lesion_agreement(A, 2 * A), 1.0)


def test_modules_split_two_blocks():
    R = np.zeros((6, 6))
    R[:3, :3] = 0.8; R[3:, 3:] = 0.8; R[:3, 3:] = R[3:, :3] = -0.1
    np.fill_diagonal(R, 0)
    lab = validate.modules(R)
    assert len(set(lab[:3])) == 1 and len(set(lab[3:])) == 1 and lab[0] != lab[3]
