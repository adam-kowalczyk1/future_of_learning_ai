"""Zaślepka einshape (nieinstalowane): utils.einshape podmieniane na einops w modele.py."""
from typing import Generic, TypeVar

T = TypeVar("T")


class Backend(Generic[T]):
    pass
