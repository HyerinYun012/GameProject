"""In-game clock calculations shared by gameplay and UI code."""

from __future__ import annotations

try:
    from .game_config import (
        DAWN_START_MINUTES,
        DAY_START_MINUTES,
        DUSK_START_MINUTES,
        GAME_DAY_MINUTES,
        NIGHT_SP_RECOVERY_MULTIPLIER,
        NIGHT_START_MINUTES,
    )
except ImportError:  # pragma: no cover - direct script execution support.
    from game_config import (
        DAWN_START_MINUTES,
        DAY_START_MINUTES,
        DUSK_START_MINUTES,
        GAME_DAY_MINUTES,
        NIGHT_SP_RECOVERY_MULTIPLIER,
        NIGHT_START_MINUTES,
    )


def format_game_time(game_minutes: float) -> str:
    """Return a wrapping 12-hour clock label for the current game time."""
    minute = int(game_minutes % GAME_DAY_MINUTES)
    hour = minute // 60
    display_hour = hour % 12 or 12
    return f"{display_hour:02d}:{minute % 60:02d}"


def game_time_period(game_minutes: float) -> str:
    """Return the Korean AM/PM label displayed beside the clock."""
    minute = game_minutes % GAME_DAY_MINUTES
    return "오전" if minute < 12 * 60 else "오후"


def night_darkness_progress(game_minutes: float) -> float:
    """Return 0 in daylight and a smooth 0..1 dusk/night/dawn amount."""
    minute = game_minutes % GAME_DAY_MINUTES
    if DUSK_START_MINUTES <= minute < NIGHT_START_MINUTES:
        return (minute - DUSK_START_MINUTES) / (
            NIGHT_START_MINUTES - DUSK_START_MINUTES
        )
    if minute >= NIGHT_START_MINUTES or minute < DAWN_START_MINUTES:
        return 1.0
    if DAWN_START_MINUTES <= minute < DAY_START_MINUTES:
        return 1.0 - (minute - DAWN_START_MINUTES) / (
            DAY_START_MINUTES - DAWN_START_MINUTES
        )
    return 0.0


def stamina_recovery_multiplier(game_minutes: float) -> float:
    """Return the daytime rate or the 30%-slower full-night rate."""
    minute = game_minutes % GAME_DAY_MINUTES
    if minute >= NIGHT_START_MINUTES or minute < DAWN_START_MINUTES:
        return NIGHT_SP_RECOVERY_MULTIPLIER
    return 1.0
