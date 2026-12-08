"""
validate.py – the checks a connectivity map has to pass before we trust it (study e1-validation).

activity_flow(X_fit, X_test, method)
    Activity-flow mapping (Cole et al. 2016): predict each filter's activation on held-out images from the other
    filters of the same layer through the connectivity estimated on fitting images, and score the prediction by
    its correlation with the real activation.
      pearson   â_j = Σ_{i≠j} r_ij z_i                (Cole's original, Pearson FC)
      partial   â_j = Σ_{i≠j} β_ij z_i, β_ij = −P_ij / P_jj from the Ledoit-Wolf precision matrix
                (multiple-regression FC, the edge eAFC uses within a layer)
split_half(R_a, R_b)
    Reliability: correlation of the edges estimated on two disjoint halves of the images.
lesion_agreement(R, I)
    Spearman correlation between an edge map and the pair-lesion interactions, over all filter pairs.
modules(R)
    Louvain communities of the graph of positive edges (exploratory: within- vs across-module lesions).
"""

import networkx as nx
import numpy as np
from scipy.stats import spearmanr

from . import edges


def activity_flow(X_fit, X_test, method):
    """Returns (mean held-out r over live units, per-unit r with NaN for dead units)."""
    units = edges.live_units(X_fit)
    mu, sd = X_fit[:, units].mean(0), X_fit[:, units].std(0)
    Zt = (X_test[:, units] - mu) / sd
    if method == "pearson":
        Wt = edges.pearson(X_fit)[np.ix_(units, units)]
    elif method == "partial":
        P, _ = edges.precision(X_fit, units)
        P = P[np.ix_(units, units)]
        Wt = -P / np.diag(P)[None, :]
        np.fill_diagonal(Wt, 0.0)
    else:
        raise ValueError(method)
    pred = Zt @ Wt
    r = np.full(X_fit.shape[1], np.nan)
    for k, j in enumerate(np.flatnonzero(units)):
        a, b = pred[:, k], Zt[:, k]
        r[j] = np.corrcoef(a, b)[0, 1] if a.std() > 0 and b.std() > 0 else np.nan
    return float(np.nanmean(r)), r


def split_half(R_a, R_b):
    return float(np.corrcoef(edges.upper(R_a), edges.upper(R_b))[0, 1])


def lesion_agreement(R, I):
    return float(spearmanr(edges.upper(R), edges.upper(I)).statistic)


def modules(R, seed=0, resolution=1.0):
    """Module label per unit (Louvain on positive edges); isolated units get their own label."""
    n = R.shape[0]
    G = nx.Graph()
    G.add_nodes_from(range(n))
    for i, j in zip(*np.triu_indices(n, 1)):
        if R[i, j] > 0:
            G.add_edge(int(i), int(j), weight=float(R[i, j]))
    labels = np.zeros(n, int)
    for k, com in enumerate(nx.community.louvain_communities(G, weight="weight", resolution=resolution, seed=seed)):
        labels[list(com)] = k
    return labels
