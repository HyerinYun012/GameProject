"""Species affinity rules and map population policy."""

from __future__ import annotations

try:
    from .game_config import AFFINITY_NEAR_FRIENDLY, MAP_NATIVE_AI_KINDS
except ImportError:  # pragma: no cover - direct script execution support.
    from game_config import AFFINITY_NEAR_FRIENDLY, MAP_NATIVE_AI_KINDS


def affinity_relationship(value: int) -> str:
    """Return the relationship tier for an affinity score."""
    if value >= 100:
        return "reconciled"
    if value >= AFFINITY_NEAR_FRIENDLY:
        return "near_friendly"
    if value >= 40:
        return "wary"
    return "hostile"


def desired_map_species(
    map_name: str, species_affinity: dict[str, int]
) -> tuple[str, ...]:
    """Return native animals and hostile or wary species that follow downstream."""
    desired = list(MAP_NATIVE_AI_KINDS.get(map_name, ()))
    if map_name in ("wolf_map.json", "bear_map.json"):
        if species_affinity.get("crow", 0) < AFFINITY_NEAR_FRIENDLY:
            desired.append("crow")
    if map_name == "bear_map.json":
        if species_affinity.get("wolf", 0) < AFFINITY_NEAR_FRIENDLY:
            desired.append("wolf")
    return tuple(desired)
