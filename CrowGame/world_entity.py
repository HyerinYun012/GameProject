"""Stateful wrappers for resource and event definitions loaded from Tiled maps."""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

try:
    from .game_config import FRUIT_TREE_UNRIPE_SPRITE
    from .map_system import (
        GID_DIAGONAL_FLIP,
        GID_HORIZONTAL_FLIP,
        GID_VERTICAL_FLIP,
        WorldEntityDefinition,
    )
except ImportError:  # pragma: no cover - direct script execution support.
    from game_config import FRUIT_TREE_UNRIPE_SPRITE
    from map_system import (
        GID_DIAGONAL_FLIP,
        GID_HORIZONTAL_FLIP,
        GID_VERTICAL_FLIP,
        WorldEntityDefinition,
    )


@dataclass(slots=True)
class WorldEntity:
    definition: WorldEntityDefinition
    hp: int
    visible: bool = True
    completed: bool = False
    cooldown_remaining: float = 0.0
    is_on: bool = False
    reward_claimed: bool = False

    @classmethod
    def create(cls, definition: WorldEntityDefinition) -> "WorldEntity":
        return cls(
            definition=definition,
            hp=max(1, int(definition.properties.get("hp", 1))),
            is_on=bool(definition.properties.get("is_on", False)),
        )

    @property
    def sprite_path(self) -> Path:
        if (
            self.definition.entity_type == "fruit_tree"
            and self.cooldown_remaining > 0
        ):
            return FRUIT_TREE_UNRIPE_SPRITE
        if self.definition.entity_type == "generator_switch":
            if not self.is_on and self.definition.alternate_sprite_path:
                return self.definition.alternate_sprite_path
        elif self.completed and self.definition.alternate_sprite_path:
            return self.definition.alternate_sprite_path
        return self.definition.sprite_path


def tiled_gid_transform(raw_gid: int) -> tuple[float, str]:
    """Convert Tiled's three flip bits to Pico2D rotation/flip values."""
    horizontal = bool(raw_gid & GID_HORIZONTAL_FLIP)
    vertical = bool(raw_gid & GID_VERTICAL_FLIP)
    diagonal = bool(raw_gid & GID_DIAGONAL_FLIP)
    if diagonal:
        if horizontal and vertical:
            return math.pi / 2, "h"
        if horizontal:
            return math.pi / 2, ""
        if vertical:
            return -math.pi / 2, ""
        return -math.pi / 2, "h"
    flip = ("h" if horizontal else "") + ("v" if vertical else "")
    return 0.0, flip
