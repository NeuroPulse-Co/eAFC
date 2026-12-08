import numpy as np
import torch
import torch.nn.functional as F

from eafc import edges


def test_per_input_terms_sum_to_conv_output(net):
    u = F.relu(torch.randn(2, 32, 32, 32))
    terms = edges.per_input_terms(net.conv2, u)
    assert torch.allclose(terms.sum(1) + net.conv2.bias[None, :, None, None], net.conv2(u), atol=1e-4)


def test_contribution_rows_sum_to_scaled_preactivation(net, loader):
    """Ungated: Σ_i EC[i, j] = mean over images and positions of s_j · (conv2(u) − b)_j."""
    ec = edges.contribution(net, loader, gate=False)[("conv1", "conv2")]
    assert ec.shape == (32, 64)
    rec = {}
    h = net.conv2.register_forward_pre_hook(lambda _m, inp: rec.setdefault("u", []).append(inp[0]))
    with torch.no_grad():
        for x, _ in loader:
            net(x)
    h.remove()
    u = torch.cat(rec["u"])
    s = net.bn2.weight / torch.sqrt(net.bn2.running_var + net.bn2.eps)
    with torch.no_grad():
        want = ((net.conv2(u) - net.conv2.bias[None, :, None, None]) * s[None, :, None, None]).mean((0, 2, 3))
    assert np.allclose(ec.sum(0), want.double().numpy(), atol=1e-5)


def test_gated_contribution_differs_and_is_finite(net, loader):
    g = edges.contribution(net, loader, gate=True)[("conv1", "conv2")]
    u = edges.contribution(net, loader, gate=False)[("conv1", "conv2")]
    assert np.isfinite(g).all() and not np.allclose(g, u)


def test_head_contributions_sum_to_logits(net, loader):
    contrib, bias, out, labels = edges.head_contributions(net, loader)
    assert contrib.shape == (24, 64, 10) and labels.shape == (24,)
    with torch.no_grad():
        logits = torch.cat([net(x) for x, _ in loader]).double().numpy()
    assert np.allclose(contrib.sum(1) + bias, logits, atol=1e-4)
    assert np.allclose(out, logits, atol=1e-6)


def test_partial_correlation_removes_a_chain():
    """x → y → z: x and z correlate, but not once y is accounted for."""
    rng = np.random.default_rng(0)
    x = rng.standard_normal(20000)
    y = x + 0.5 * rng.standard_normal(20000)
    z = y + 0.5 * rng.standard_normal(20000)
    X = np.c_[x, y, z]
    assert edges.pearson(X)[0, 2] > 0.7
    assert abs(edges.partial(X)[0, 2]) < 0.05
    assert edges.partial(X)[0, 1] > 0.5


def test_dead_units_get_zero_edges():
    rng = np.random.default_rng(0)
    X = rng.standard_normal((500, 4)); X[:, 2] = 0.0
    for R in (edges.pearson(X), edges.partial(X)):
        assert np.all(R[2] == 0) and np.all(R[:, 2] == 0) and np.isfinite(R).all()


def test_map_corr_matches_brute_force(net, loader):
    mom = edges.map_moments(net, loader, convs=["conv1"])["conv1"]
    rec = []
    h = net.bn1.register_forward_hook(lambda _m, _i, out: rec.append(F.relu(out)))
    with torch.no_grad():
        for x, _ in loader:
            net(x)
    h.remove()
    a = torch.cat(rec).transpose(0, 1).reshape(32, -1).double().numpy().T     # (B·H·W, C)
    assert np.allclose(edges.map_corr(mom), edges.pearson(a), atol=1e-8)


def test_kernel_cosine_identical_filters():
    w = torch.randn(4, 3, 3, 3)
    w[1] = 2 * w[0]
    R = edges.kernel_cosine(w)
    assert np.isclose(R[0, 1], 1.0) and R[0, 0] == 0.0
