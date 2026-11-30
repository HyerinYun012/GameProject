"""Runtime value objects that can exist in the game world."""

from __future__ import annotations

import math
from dataclasses import dataclass

try:
    from .game_config import PROJECTILE_RELEASE_DELAY
    from .game_model import ItemStack, SlotRef
except ImportError:  # pragma: no cover - direct script execution support.
    from game_config import PROJECTILE_RELEASE_DELAY
    from game_model import ItemStack, SlotRef


@dataclass(slots=True)
class DragState:
    source: SlotRef
    item_id: str
    x: float
    y: float


@dataclass(slots=True)
class WorldDrop:
    stack: ItemStack
    x: float
    y: float
    pickup_enabled: bool = True
    large_icon: bool = False
    pickup_origin_x: float | None = None
    pickup_origin_y: float | None = None


@dataclass(slots=True)
class PlacedUtility:
    item_id: str
    x: float
    y: float


@dataclass(slots=True)
class DistractionPulse:
    x: float
    y: float
    radius: float
    duration: float
    elapsed: float = 0.0

    @property
    def progress(self) -> float:
        if self.duration <= 0.0:
            return 1.0
        return min(max(self.elapsed / self.duration, 0.0), 1.0)

    @property
    def alive(self) -> bool:
        return self.elapsed < self.duration

    def advance(self, dt: float) -> None:
        self.elapsed += max(0.0, dt)


@dataclass(slots=True)
class ThrownProjectile:
    item_id: str
    start_x: float
    start_y: float
    target_x: float
    target_y: float
    duration: float
    arc_height: float
    durability: int | None
    elapsed: float = -PROJECTILE_RELEASE_DELAY

    @property
    def progress(self) -> float:
        if self.duration <= 0:
            return 1.0
        return min(max(self.elapsed / self.duration, 0.0), 1.0)

    @property
    def position(self) -> tuple[float, float]:
        progress = self.progress
        return (
            self.start_x + (self.target_x - self.start_x) * progress,
            self.start_y
            + (self.target_y - self.start_y) * progress
            + math.sin(math.pi * progress) * self.arc_height,
        )

    @property
    def landed(self) -> bool:
        return self.elapsed >= self.duration

    def advance(self, dt: float) -> tuple[tuple[float, float], tuple[float, float]]:
        previous = self.position
        self.elapsed += dt
        return previous, self.position
