"""
edges.py – the edges of effective AFC (eAFC) over a network's hidden filters.

Effective edges, between layers (directed, signed, exact)
  A conv layer's pre-activation is a sum of one term per input channel:
      z_j(x, p) = Σ_i (W_ji ⋆ u_i)(x, p) + b_j
  where u_i is the next layer's actual input from filter i (post-ReLU, after any pooling). So the contribution of
  filter i to filter j is read off exactly, with nothing approximated. The BatchNorm after the next conv is an affine
  map per output channel; its scale s_j = γ_j / √(var_j + ε) multiplies every term and is included.

      contribution(model, loader)   {(conv, next): EC (C_in, C_out)}: mean over images and positions of
                                    s_j · (W_ji ⋆ u_i), by default only where filter j ends up active (z_j > 0)
      head_contributions(model, loader)
                                    per-image contribution of every last-conv filter to every head unit; their
                                    sum plus the head bias is the head output exactly (for Conv2Net: the logits)

Functional edges, within a layer (undirected)
  pearson(X)        Pearson correlation of pooled filter activations (the plain "FC" baseline)
  partial(X)        partial correlation from a Ledoit-Wolf shrunk precision matrix (removes shared drive)
  map_corr(m)       correlation of whole spatial maps over images × positions, from map_moments()

Baseline (weights only)
  kernel_cosine(weight)   cosine similarity of the filters' flattened kernels
"""

import copy

import numpy as np
import torch
import torch.nn.functional as F
from sklearn.covariance import LedoitWolf


def _eval_copy(model):
    m = copy.deepcopy(model).eval()
    for p in m.parameters():
        p.requires_grad_(False)
    return m


def _bn_scale(bn):
    return bn.weight / torch.sqrt(bn.running_var + bn.eps)


def _batches(loader, max_batches):
    for b, batch in enumerate(loader):
        if max_batches is not None and b >= max_batches:
            break
        yield batch


# ── effective edges ───────────────────────────────────────────

def per_input_terms(conv, u):
    """(B, C_in, C_out, H', W'): the term each input channel of u adds to conv's output (bias excluded)."""
    terms = [F.conv2d(u[:, i:i + 1], conv.weight[:, i:i + 1], None, conv.stride, conv.padding, conv.dilation)
             for i in range(u.shape[1])]
    return torch.stack(terms, 1)


@torch.no_grad()
def contribution(model, loader, max_batches=None, gate=True):
    """{(conv, next conv): EC (C_in, C_out) float64}. See the module docstring."""
    m = _eval_copy(model)
    bn_of = {c: bn for c, bn, _ in m.CONV_SEQ}
    links = [(c, n) for c, _, n in m.CONV_SEQ if n is not None]
    store, hooks = {}, []
    for c, n in links:
        hooks.append(getattr(m, n).register_forward_pre_hook(
            lambda _m, inp, k=(c, n): store.__setitem__(("in",) + k, inp[0])))
        hooks.append(getattr(m, bn_of[n]).register_forward_hook(
            lambda _m, _i, out, k=(c, n): store.__setitem__(("out",) + k, out)))
    tot = {k: 0.0 for k in links}
    cnt = {k: 0 for k in links}
    try:
        for x, _ in _batches(loader, max_batches):
            m(x)
            for c, n in links:
                conv, bn = getattr(m, n), getattr(m, bn_of[n])
                u, z = store[("in", c, n)], store[("out", c, n)]
                w = _bn_scale(bn)[None, :, None, None] * ((z > 0).to(z.dtype) if gate else 1.0)
                ec = torch.zeros(u.shape[1], conv.out_channels, dtype=torch.float64, device=u.device)
                for i in range(u.shape[1]):          # one input channel at a time bounds memory
                    t = F.conv2d(u[:, i:i + 1], conv.weight[:, i:i + 1], None,
                                 conv.stride, conv.padding, conv.dilation)
                    ec[i] = (t * w).sum((0, 2, 3)).double()
                tot[(c, n)] = tot[(c, n)] + ec
                cnt[(c, n)] += z.shape[0] * z.shape[2] * z.shape[3]
    finally:
        for h in hooks:
            h.remove()
    return {k: (tot[k] / max(cnt[k], 1)).cpu().numpy() for k in links}


@torch.no_grad()
def head_contributions(model, loader, max_batches=None):
    """
    Returns (contrib (N, C_last, out) float64, bias (out,), head_out (N, out), labels (N,)).
    contrib[:, j, :] is filter j's exact contribution to the head layer `model.FC_AFTER_CONV`.
    """
    m = _eval_copy(model)
    last = m.CONV_SEQ[-1][0]
    n_ch = getattr(m, last).out_channels
    fc = getattr(m, m.FC_AFTER_CONV)
    rec, outs, cs, ys = {}, [], [], []
    h1 = fc.register_forward_pre_hook(lambda _m, inp: rec.__setitem__("u", inp[0]))
    h2 = fc.register_forward_hook(lambda _m, _i, out: rec.__setitem__("o", out))
    Wv = fc.weight.view(fc.out_features, n_ch, -1).double()
    try:
        for x, y in _batches(loader, max_batches):
            m(x)
            u = rec["u"].view(len(x), n_ch, -1).double()
            cs.append(torch.einsum("bjp,cjp->bjc", u, Wv).cpu())
            outs.append(rec["o"].double().cpu()); ys.append(y.cpu())
    finally:
        h1.remove(); h2.remove()
    bias = fc.bias.double().cpu() if fc.bias is not None else torch.zeros(fc.out_features, dtype=torch.float64)
    return torch.cat(cs).numpy(), bias.numpy(), torch.cat(outs).numpy(), torch.cat(ys).numpy()


# ── functional edges within a layer ───────────────────────────

def live_units(X, tol=1e-12):
    return X.std(0) > tol


def _standardise(X, units):
    Z = np.zeros_like(X, dtype=np.float64)
    Xu = X[:, units].astype(np.float64)
    Z[:, units] = (Xu - Xu.mean(0)) / Xu.std(0)
    return Z


def pearson(X):
    """(U, U) Pearson correlation of the columns of X; dead units get 0 edges; diagonal 0."""
    units = live_units(X)
    Z = _standardise(X, units)
    R = Z.T @ Z / len(Z)
    np.fill_diagonal(R, 0.0)
    return R


def precision(X, units=None):
    """Ledoit-Wolf shrunk precision matrix of the standardised live columns, embedded in (U, U) with zeros."""
    units = live_units(X) if units is None else units
    Z = _standardise(X, units)[:, units]
    P = np.zeros((X.shape[1], X.shape[1]))
    P[np.ix_(units, units)] = LedoitWolf(assume_centered=True).fit(Z).precision_
    return P, units


def partial(X):
    """(U, U) partial correlation −P_ij / √(P_ii P_jj); dead units get 0 edges; diagonal 0."""
    P, units = precision(X)
    d = np.sqrt(np.where(units, np.diag(P), 1.0))
    R = -P / np.outer(d, d)
    R[~units] = 0.0; R[:, ~units] = 0.0
    np.fill_diagonal(R, 0.0)
    return R


@torch.no_grad()
def map_moments(model, loader, convs=None, max_batches=None):
    """
    {conv: dict(n, s (C,), ss (C, C))}: count, sum and sum of outer products of the post-ReLU channel vector over
    every image and spatial position, so whole-map correlations need no stored activations.
    """
    m = _eval_copy(model)
    bn_of = {c: bn for c, bn, _ in m.CONV_SEQ}
    convs = [c for c, _, _ in m.CONV_SEQ] if convs is None else list(convs)
    store, hooks = {}, []
    for c in convs:
        hooks.append(getattr(m, bn_of[c]).register_forward_hook(
            lambda _m, _i, out, c=c: store.__setitem__(c, F.relu(out))))
    mom = {c: dict(n=0, s=0.0, ss=0.0) for c in convs}
    try:
        for x, _ in _batches(loader, max_batches):
            m(x)
            for c in convs:
                a = store[c].transpose(0, 1).reshape(store[c].shape[1], -1).double()   # (C, B·H·W)
                mom[c]["n"] += a.shape[1]
                mom[c]["s"] = mom[c]["s"] + a.sum(1)
                mom[c]["ss"] = mom[c]["ss"] + a @ a.T
    finally:
        for h in hooks:
            h.remove()
    return {c: dict(n=v["n"], s=v["s"].cpu().numpy(), ss=v["ss"].cpu().numpy()) for c, v in mom.items()}


def map_corr(mom, tol=1e-12):
    """(C, C) correlation of whole spatial maps from one entry of map_moments(); dead units 0; diagonal 0."""
    n, s, ss = mom["n"], mom["s"], mom["ss"]
    mu = s / n
    cov = ss / n - np.outer(mu, mu)
    sd = np.sqrt(np.clip(np.diag(cov), 0, None))
    live = sd > tol
    R = np.zeros_like(cov)
    R[np.ix_(live, live)] = cov[np.ix_(live, live)] / np.outer(sd[live], sd[live])
    np.fill_diagonal(R, 0.0)
    return R


def codrive(R, ec):
    """
    (C, C) co-drive: R_ij · cos(EC_i, EC_j), where EC_i is filter i's row of exact contributions to the next
    layer (contribution()). High when two filters fire together AND push the next layer the same way, the
    combination of functional and effective connectivity that eAFC is built on. Diagonal 0.
    """
    e = ec / (np.linalg.norm(ec, axis=1, keepdims=True) + 1e-12)
    D = R * (e @ e.T)
    np.fill_diagonal(D, 0.0)
    return D


def kernel_cosine(weight):
    """(C_out, C_out) cosine similarity of a conv layer's flattened filter kernels; diagonal 0."""
    w = weight.detach().reshape(weight.shape[0], -1).double().cpu().numpy()
    w = w / (np.linalg.norm(w, axis=1, keepdims=True) + 1e-12)
    R = w @ w.T
    np.fill_diagonal(R, 0.0)
    return R


def upper(R):
    """Upper-triangle entries (i < j) of a square matrix, in the order of np.triu_indices."""
    return R[np.triu_indices(R.shape[0], 1)]
