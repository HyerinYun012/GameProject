"""Small immutable value objects and direction helpers."""

from __future__ import annotations

import math
from dataclasses import dataclass


def direction_from_vector(dx: float, dy: float, fallback: str = "down") -> str:
    """Quantize a vector to the nearest of the character sheet's 8 directions."""
    if math.isclose(dx, 0.0) and math.isclose(dy, 0.0):
        return fallback
    octant = round(math.atan2(dy, dx) / (math.pi / 4.0)) % 8
    return (
        "right",
        "up_right",
        "up",
        "up_left",
        "left",
        "down_left",
        "down",
        "down_right",
    )[octant]


@dataclass(frozen=True, slots=True)
class SpriteFrame:
    """One source rectangle in a sprite sheet."""

    left: int
    top: int
    flip: str = ""


@dataclass(frozen=True, slots=True)
class Rect:
    """Center-based rectangle used by the game UI and world interactions."""

    cx: float
    cy: float
    width: float
    height: float

    @property
    def left(self) -> float:
        return self.cx - self.width / 2

    @property
    def right(self) -> float:
        return self.cx + self.width / 2

    @property
    def bottom(self) -> float:
        return self.cy - self.height / 2

    @property
    def top(self) -> float:
        return self.cy + self.height / 2

    def contains(self, x: float, y: float) -> bool:
        return self.left <= x <= self.right and self.bottom <= y <= self.top
