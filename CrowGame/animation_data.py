"""Character sprite-sheet coordinates and authored tool motion paths."""

from __future__ import annotations

try:
    from .game_config import DIRECTIONS, FRAME_WIDTH
    from .geometry import SpriteFrame
except ImportError:  # pragma: no cover - direct script execution support.
    from game_config import DIRECTIONS, FRAME_WIDTH
    from geometry import SpriteFrame


def frames_at(
    row: int, xs: tuple[int, ...] | list[int], flip: str = ""
) -> tuple[SpriteFrame, ...]:
    return tuple(SpriteFrame(x, row, flip) for x in xs)


# Each stored x value is the visual centre of an 80x72 crop in the v26 sheet.
DIRECTION_SHEET_META = {
    "up": (0, 0),
    "down": (0, 1),
    "up_right": (1, 0),
    "down_left": (1, 1),
    "right": (2, 0),
    "left": (2, 1),
    "down_right": (3, 0),
    "up_left": (3, 1),
}
STANDARD_FRAME_CENTERS = (
    (260, 342, 425, 508),
    (717, 800, 884, 971),
    (1174, 1258, 1343, 1425),
    (1628, 1712, 1798, 1884),
)
HURT_FRAME_CENTERS = (
    (336, 436),
    (794, 889),
    (1250, 1346),
    (1709, 1805),
)
DEATH_FRAME_CENTERS = (
    (239, 312, 386, 462, 537),
    (703, 773, 845, 918, 993),
    (1158, 1227, 1300, 1376, 1452),
    (1612, 1680, 1746, 1827, 1900),
)


def sheet_frames(
    direction: str,
    centers: tuple[tuple[int, ...], ...],
    row_tops: tuple[int, int],
) -> tuple[SpriteFrame, ...]:
    group, row = DIRECTION_SHEET_META[direction]
    return frames_at(
        row_tops[row],
        tuple(center - FRAME_WIDTH // 2 for center in centers[group]),
    )


IDLE_FRAMES: dict[str, tuple[SpriteFrame, ...]] = {
    direction: sheet_frames(direction, STANDARD_FRAME_CENTERS, (4, 76))
    for direction in DIRECTIONS
}
WALK_FRAMES: dict[str, tuple[SpriteFrame, ...]] = {
    direction: sheet_frames(direction, STANDARD_FRAME_CENTERS, (164, 236))
    for direction in DIRECTIONS
}
MOVE_FRAMES = WALK_FRAMES
RUN_FRAMES: dict[str, tuple[SpriteFrame, ...]] = {
    direction: sheet_frames(direction, STANDARD_FRAME_CENTERS, (321, 393))
    for direction in DIRECTIONS
}
HURT_FRAMES: dict[str, tuple[SpriteFrame, ...]] = {
    direction: sheet_frames(direction, HURT_FRAME_CENTERS, (477, 546))
    for direction in DIRECTIONS
}
DEATH_FRAMES: dict[str, tuple[SpriteFrame, ...]] = {
    direction: sheet_frames(direction, DEATH_FRAME_CENTERS, (626, 715))
    for direction in DIRECTIONS
}

ACTION_BODY_FRAMES: dict[str, dict[str, tuple[SpriteFrame, ...]]] = {
    state: {direction: IDLE_FRAMES[direction] for direction in DIRECTIONS}
    for state in ("attack", "axe", "mine", "fish")
}
VERTICAL_TOOL_FRAMES: dict[str, tuple[SpriteFrame, ...]] = {
    direction: ACTION_BODY_FRAMES["attack"][direction]
    for direction in ("down", "up")
}
CUSTOM_SIDE_BODY_FRAMES: dict[str, tuple[SpriteFrame, ...]] = {
    direction: ACTION_BODY_FRAMES["attack"][direction]
    for direction in ("right", "left")
}
SIDE_ACTION_FRAMES: dict[str, dict[str, tuple[SpriteFrame, ...]]] = {
    state: ACTION_BODY_FRAMES[state]
    for state in ("attack", "axe", "mine", "fish")
}

CUSTOM_SIDE_TOOL_PATHS = {
    "axe": (
        (
            (16.0, 105.0, 0.95),
            (37.0, 96.0, 0.40),
            (60.0, 69.0, -0.72),
            (43.0, 85.0, -0.05),
        ),
        62,
    ),
    "mine": (
        (
            (14.0, 106.0, 0.82),
            (36.0, 95.0, 0.30),
            (59.0, 68.0, -0.64),
            (42.0, 84.0, -0.03),
        ),
        62,
    ),
    "fish": (
        (
            (18.0, 96.0, -0.48),
            (40.0, 92.0, -0.08),
            (66.0, 80.0, 0.48),
            (44.0, 88.0, 0.04),
        ),
        68,
    ),
    "attack": (
        (
            (17.0, 103.0, 0.94),
            (42.0, 92.0, 0.28),
            (69.0, 73.0, -0.58),
            (45.0, 86.0, 0.02),
        ),
        66,
    ),
}

UNIFIED_ACTION_FRAMES = VERTICAL_TOOL_FRAMES
ATTACK_FRAMES = ACTION_BODY_FRAMES["attack"]
