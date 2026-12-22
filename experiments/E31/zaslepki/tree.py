"""Zaślepka dm-tree (nieinstalowane): tylko map_structure."""
from torch.utils._pytree import tree_map


def map_structure(f, *t): return tree_map(f, *t)
