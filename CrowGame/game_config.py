"""Static gameplay tuning values and asset locations.

Keeping configuration in one dependency-light module lets gameplay classes share
the same values without importing the application entry point.
"""

from __future__ import annotations

import math
from pathlib import Path

try:
    from .map_system import MAP_SCALE
except ImportError:  # pragma: no cover - direct script execution support.
    from map_system import MAP_SCALE


WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 720
FRAME_WIDTH = 80
FRAME_HEIGHT = 72
CHARACTER_WIDTH = 240
CHARACTER_HEIGHT = 216
MAX_HP = 100.0
MAX_SP = 100.0
SP_DRAIN_PER_SECOND = 25.0
SP_RECOVERY_PER_SECOND = 18.0
NIGHT_SP_RECOVERY_MULTIPLIER = 0.70
SP_RUN_RESTART_THRESHOLD = 20.0
CAMERA_ZOOM = 0.50
GAME_MINUTES_PER_REAL_SECOND = 3.0
GAME_DAY_MINUTES = 24.0 * 60.0
GAME_START_MINUTES = 8.0 * 60.0
DAWN_START_MINUTES = 5.0 * 60.0
DAY_START_MINUTES = 7.0 * 60.0
DUSK_START_MINUTES = 17.0 * 60.0
NIGHT_START_MINUTES = 20.0 * 60.0
SLEEP_ALLOWED_START_MINUTES = 17.0 * 60.0
SLEEP_WAKE_MINUTES = 8.0 * 60.0
SLEEP_FAST_FORWARD_MINUTES_PER_REAL_SECOND = 240.0
NIGHT_AMBIENT_ALPHA = 82
NIGHT_EXTERIOR_ALPHA = 245
NIGHT_VISION_RADIUS = 100.0
TORCH_VISION_RADIUS = 260.0
NIGHT_VISION_FEATHER = 96.0
NIGHT_MASK_SIZE = 768
INTERACTION_SCREEN_DISTANCE = 125.0
AUTO_PICKUP_SCREEN_DISTANCE = 115.0
THROWN_DROP_REARM_MOVEMENT = 30.0
FRUIT_COOLDOWN_SECONDS = 30.0
THROWN_DROP_MIN_SCREEN_DISTANCE = 80.0
THROWN_DROP_MAX_SCREEN_DISTANCE = 130.0
THROWN_DROP_SCREEN_SIZE = 76.0
WORLD_TILE_SIZE = 32.0 * MAP_SCALE
PROJECTILE_MAX_TILES = 5.0
PROJECTILE_SCREEN_SPEED = 760.0
PROJECTILE_ARC_SCREEN_HEIGHT = 92.0
PROJECTILE_RELEASE_DELAY = 0.10
THROWABLE_ITEM_IDS = frozenset({"wooden_spear", "stone_spear", "stone"})
STONE_DISTRACTION_HEARING_TILES = {
    "crow": 9.0,
    "wolf": 11.0,
    "bear": 7.0,
}
STONE_DISTRACTION_SECONDS = 4.0
STONE_DISTRACTION_ARRIVAL_TILES = 0.4
STONE_DISTRACTION_PULSE_SECONDS = 0.7
PROJECTILE_DAMAGE = {
    "wooden_spear": 15,
    "stone_spear": 30,
    "stone": 18,
}
MELEE_DAMAGE = {
    "wooden_sword": 10,
    "stone_sword": 20,
}
MELEE_RANGE_TILES = {"wooden_sword": 1.2, "stone_sword": 1.2}
UNARMED_DAMAGE = 5
UNARMED_RANGE_TILES = 1.0
PLACED_UTILITY_SCREEN_DISTANCE = 130.0
UTILITY_PLACEMENT_SCREEN_DISTANCE = 105.0
INSTALLABLE_ITEM_IDS = frozenset({"travel_bedding", "campfire"})
FISHING_BITE_MIN_SECONDS = 1.5
FISHING_BITE_MAX_SECONDS = 4.0
FISHING_REACTION_SECONDS = 1.0
FISHING_TENSION_RISE_PER_SECOND = 58.0
FISHING_TENSION_FALL_PER_SECOND = 46.0
FISHING_SAFE_TENSION_MIN = 42.0
FISHING_SAFE_TENSION_MAX = 62.0
FISHING_DANGER_TENSION_MIN = 8.0
FISHING_DANGER_TENSION_MAX = 90.0
FISHING_DANGER_HOLD_SECONDS = 0.60
FISHING_CAPTURE_PER_SECOND = 18.0
FISHING_CAPTURE_LOSS_PER_SECOND = 14.0
GAME_TITLE = "The Last Wile Human"
CUTSCENE_FADE_SECONDS = 0.65
CUTSCENE_HOLD_SECONDS = 3.60
CUTSCENE_FAST_FORWARD_RATE = 2.0
CUTSCENE_CONTROLS_HEIGHT = 60
LOBBY_FADE_SECONDS = 0.65
PLACED_UTILITY_WORLD_SIZES = {
    "travel_bedding": (240.0, 170.0),
    "campfire": (190.0, 190.0),
}

PACKAGE_DIR = Path(__file__).resolve().parent
ASSET_DIR = PACKAGE_DIR / "assets"
LOBBY_MUSIC_PATH = PACKAGE_DIR / "Where_the_Light_Remains.mp3"
GAMEPLAY_AMBIENCE_TRACKS = (
    (PACKAGE_DIR / "gentle_forest_wind.wav", 44),
    (PACKAGE_DIR / "soft_forest_birds.wav", 32),
)
ACTION_SOUND_DIR = ASSET_DIR / "audio" / "actions"
ACTION_SOUND_FILES = {  # filename and mixer volume (0–128)
    "axe": ("axe_chop.wav", 58),
    "mine": ("pickaxe_strike.wav", 55),
    "attack_swing": ("attack_swing.wav", 46),
    "attack_hit": ("attack_hit.wav", 57),
    "fishing_cast": ("fishing_cast.wav", 51),
    "fishing_bite": ("fishing_bite.wav", 60),
}
LOBBY_BACKGROUND_PATH = ASSET_DIR / "ui" / "lobby_background.png"
LOBBY_BUTTON_PATH = ASSET_DIR / "ui" / "lobby_button.png"
CUTSCENE_DIR = PACKAGE_DIR.parent / "ENDING"
INTRO_CUTSCENE_PATHS = tuple(
    CUTSCENE_DIR / f"story{index}.png" for index in range(1, 5)
)
CONFLICT_ENDING_CUTSCENE_PATHS = tuple(
    CUTSCENE_DIR / f"ending1-{index}.png" for index in range(1, 6)
)
RECONCILIATION_ENDING_CUTSCENE_PATHS = tuple(
    CUTSCENE_DIR / f"ending2-{index}.png" for index in range(1, 7)
)
NIGHT_MASK_PATHS = {
    False: ASSET_DIR / "ui" / "night_mask.png",
    True: ASSET_DIR / "ui" / "night_mask_torch.png",
}
FRUIT_TREE_UNRIPE_SPRITE = ASSET_DIR / "fruit_tree_unripe.png"
AWARENESS_ICON_PATHS = {
    "suspicious": ASSET_DIR / "ui" / "suspicion_question.png",
    "searching": ASSET_DIR / "ui" / "suspicion_question.png",
    "investigating": ASSET_DIR / "ui" / "suspicion_question.png",
    "alerted": ASSET_DIR / "ui" / "alert_exclamation.png",
}
AWARENESS_ICON_SCREEN_SIZE = 58.0
AWARENESS_ICON_CENTER_OFFSET = 52.0
ANIMAL_ASSET_ROOT = PACKAGE_DIR.parent / "Assets" / "Sprites" / "Animals"
GENERATED_ICON_DIR = PACKAGE_DIR / "generated" / "icons"
HELD_TOOL_ICON_PATHS = {
    "stone_axe": ASSET_DIR / "stone-axe-held-pixel-v1.png",
}
HELD_STONE_AXE_MOTION = {
    "idle": (
        (0.0, 0.0, 0.00),
        (0.0, 2.0, 0.03),
        (0.0, 0.0, 0.00),
        (0.0, -2.0, -0.03),
    ),
    "walk": (
        (-3.0, -3.0, -0.07),
        (3.0, 3.0, 0.05),
        (3.0, -3.0, 0.07),
        (-3.0, 3.0, -0.05),
    ),
    "run": (
        (-6.0, -5.0, -0.12),
        (6.0, 5.0, 0.09),
        (6.0, -5.0, 0.12),
        (-6.0, 5.0, -0.09),
    ),
}
CHARACTER_SHEET = (
    PACKAGE_DIR
    / "sprite-preview"
    / "dist"
    / "assets"
    / "adventurer-8dir-idle-walk-run-hurt-death-unified-v26.png"
)

DIRECTIONS = (
    "up",
    "up_right",
    "right",
    "down_right",
    "down",
    "down_left",
    "left",
    "up_left",
)
DIRECTION_VECTORS = {
    "up": (0.0, 1.0),
    "up_right": (math.sqrt(0.5), math.sqrt(0.5)),
    "right": (1.0, 0.0),
    "down_right": (math.sqrt(0.5), -math.sqrt(0.5)),
    "down": (0.0, -1.0),
    "down_left": (-math.sqrt(0.5), -math.sqrt(0.5)),
    "left": (-1.0, 0.0),
    "up_left": (-math.sqrt(0.5), math.sqrt(0.5)),
}
NORTH_FACING_DIRECTIONS = frozenset({"up_left", "up", "up_right"})
WEST_FACING_DIRECTIONS = frozenset({"up_left", "left", "down_left"})

STATE_FPS = {
    "idle": 4.0,
    "walk": 7.0,
    "run": 10.0,
    "hurt": 6.0,
    "death": 6.0,
    "attack": 11.0,
    "axe": 10.0,
    "mine": 10.0,
    "fish": 6.0,
}
ACTION_STATES = frozenset({"hurt", "death", "attack", "axe", "mine", "fish"})

ANIMAL_ANIMATIONS: dict[str, dict[str, tuple[int, float, bool]]] = {
    "crow": {
        "idle": (4, 8.0, True),
        "walk": (6, 14.0, True),
        "attack": (6, 14.0, False),
        "hurt": (3, 12.0, False),
        "death": (6, 10.0, False),
    },
    "wolf": {
        "idle": (4, 4.0, True),
        "walk": (6, 10.0, True),
        "attack": (6, 12.0, False),
        "hurt": (3, 12.0, False),
        "death": (6, 8.0, False),
    },
    "bear": {
        "idle": (4, 4.0, True),
        "walk": (6, 6.0, True),
        "attack": (6, 10.0, False),
        "hurt": (3, 12.0, False),
        "death": (6, 8.0, False),
    },
}
ANIMAL_CORPSE_HOLD_SECONDS = 5.0
CROW_DEATH_IMPACT_FRAME = 4
ANIMAL_STATS = {
    "crow": {
        "hp": 35,
        "size": 210.0,
        "speed": 250.0,
        "hit_radius": 68.0,
        "attack_range": 68.0,
        "attack_damage": 20.0,
        "attack_cooldown": 3.5,
    },
    "wolf": {
        "hp": 70,
        "size": 285.0,
        "speed": 200.0,
        "hit_radius": 88.0,
        "attack_range": 82.0,
        "attack_damage": 40.0,
        "attack_cooldown": 1.35,
    },
    "bear": {
        "hp": 120,
        "size": 375.0,
        "speed": 160.0,
        "hit_radius": 120.0,
        "attack_range": 105.0,
        "attack_damage": 55.0,
        "attack_cooldown": 1.8,
    },
}
MAP_NATIVE_AI_KINDS: dict[str, tuple[str, ...]] = {
    "crow_map.json": ("crow",),
    "wolf_map.json": ("wolf",),
    "bear_map.json": ("bear",),
}
MAP_AI_KINDS = MAP_NATIVE_AI_KINDS
# Each center is one animal's habitat, in world units from the map's bottom-left.
MAP_ANIMAL_HABITATS: dict[str, dict[str, tuple[tuple[float, float], ...]]] = {
    "crow_map.json": {
        "crow": ((3540, 850), (7080, 3650), (2200, 8400), (7760, 12800)),
    },
    "wolf_map.json": {
        "wolf": ((8000, 1080), (2700, 4100), (8100, 8650), (2900, 12900)),
        "crow": ((6820, 2950), (4150, 5600), (3720, 8470), (7520, 13200)),
    },
    "bear_map.json": {
        "bear": ((5210, 1560), (7510, 6200), (6600, 9310)),
        "crow": ((2950, 2250), (8060, 3030), (2370, 7270), (8730, 9760)),
        "wolf": ((8000, 1400), (3470, 4850), (2430, 8690), (9200, 7970)),
    },
}
ANIMAL_PATROL_RADII = {
    "crow": (190.0, 125.0),
    "wolf": (105.0, 105.0),
    "bear": (80.0, 80.0),
}
MAP_SPECIES = {
    "crow_map.json": "crow",
    "wolf_map.json": "wolf",
    "bear_map.json": "bear",
}
SPECIES_LABELS = {"crow": "까마귀", "wolf": "늑대", "bear": "곰"}
AFFINITY_MAX = 100
AFFINITY_NEAR_FRIENDLY = 80
AFFINITY_LOSS_PER_HIT = 5
AI_SENSES: dict[str, dict[str, float]] = {
    "crow": {
        "vision_tiles": 7.0,
        "vision_angle": 110.0,
        "alert_tiles": 10.0,
        "search_tiles": 2.0,
        "confirm_seconds": 0.8,
        "max_chase_tiles": 12.0,
        "search_seconds": 6.0,
    },
    "wolf": {
        "vision_tiles": 6.0,
        "vision_angle": 120.0,
        "alert_tiles": 8.0,
        "search_tiles": 3.0,
        "confirm_seconds": 0.5,
        "max_chase_tiles": 14.0,
        "search_seconds": 8.0,
    },
    "bear": {
        "vision_tiles": 3.0,
        "vision_angle": 120.0,
        "alert_tiles": 0.0,
        "search_tiles": 2.0,
        "confirm_seconds": 0.25,
        "max_chase_tiles": 6.0,
        "search_seconds": 6.0,
    },
}
AI_ATTACK_COOLDOWN = 1.35
AI_PROVOKED_SECONDS = 6.0
AI_ALERT_REFRESH_SECONDS = 1.25
AFFINITY_COLORS = {
    "hostile": (205, 54, 65),
    "wary": (224, 145, 54),
    "near_friendly": (81, 154, 214),
    "reconciled": (79, 190, 105),
}
