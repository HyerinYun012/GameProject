from __future__ import annotations

import sys
import unittest
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from CrowGame.game_config import (  # noqa: E402
    STONE_DISTRACTION_ARRIVAL_TILES,
    STONE_DISTRACTION_HEARING_TILES,
    STONE_DISTRACTION_PULSE_SECONDS,
    STONE_DISTRACTION_SECONDS,
)
from CrowGame.world_objects import DistractionPulse  # noqa: E402


class StoneDistractionTests(unittest.TestCase):
    def test_distraction_tuning_covers_every_animal_species(self) -> None:
        self.assertEqual({"crow", "wolf", "bear"}, set(STONE_DISTRACTION_HEARING_TILES))
        self.assertGreater(STONE_DISTRACTION_SECONDS, 0.0)
        self.assertGreater(STONE_DISTRACTION_ARRIVAL_TILES, 0.0)
        self.assertGreater(STONE_DISTRACTION_PULSE_SECONDS, 0.0)

    def test_wolves_hear_stones_farther_than_bears(self) -> None:
        self.assertGreater(
            STONE_DISTRACTION_HEARING_TILES["wolf"],
            STONE_DISTRACTION_HEARING_TILES["bear"],
        )

    def test_distraction_pulse_tracks_visual_lifetime(self) -> None:
        pulse = DistractionPulse(100.0, 200.0, 300.0, 0.5)

        self.assertTrue(pulse.alive)
        self.assertEqual(0.0, pulse.progress)
        pulse.advance(0.2)
        self.assertAlmostEqual(0.4, pulse.progress)
        pulse.advance(0.3)
        self.assertFalse(pulse.alive)
        self.assertEqual(1.0, pulse.progress)


if __name__ == "__main__":
    unittest.main()
