"""
eafc – effective artificial functional connectivity (eAFC).

A connectivity map over a network's hidden filters, held to the standard network neuroscience uses: it must predict
held-out activity and the damage done by lesions before it is used to decide what a network keeps, shares or
freezes.

  edges      exact between-layer contributions; within-layer Pearson, partial and spatial-map correlation
  lesion     single and pair knockouts, fixed or with least-squares compensation of the next layer
  validate   activity flow, split-half reliability, lesion agreement, modules
"""

__version__ = "0.1.0"
