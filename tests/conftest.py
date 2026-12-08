import sys
from pathlib import Path

import pytest
import torch

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
# Local development without installing afcprune: use the sibling checkout if present.
_sibling = ROOT.parent / "AFC-Prune"
if _sibling.exists():
    sys.path.insert(0, str(_sibling))


@pytest.fixture
def net():
    """A Conv2Net with random weights and non-trivial BatchNorm statistics, in eval mode."""
    from afcprune import models
    torch.manual_seed(0)
    m = models.build("conv2net")
    with torch.no_grad():
        for bn in (m.bn1, m.bn2):
            bn.weight.uniform_(0.5, 1.5); bn.bias.uniform_(-0.2, 0.2)
            bn.running_mean.uniform_(-0.1, 0.1); bn.running_var.uniform_(0.5, 2.0)
    return m.eval()


def batches(n_batches, bs=8, seed=1):
    g = torch.Generator().manual_seed(seed)
    return [(torch.randn(bs, 3, 32, 32, generator=g), torch.randint(0, 10, (bs,), generator=g))
            for _ in range(n_batches)]


@pytest.fixture
def loader():
    return batches(3)
