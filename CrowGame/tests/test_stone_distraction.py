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
from CrowGame.enemy_ai import EnemyAI  # noqa: E402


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

    def test_animal_records_a_heard_stone_as_its_investigation_target(self) -> None:
        wolf = EnemyAI.create("wolf", 100.0, 100.0)
        wolf.receive_alert(20.0, 20.0)
        wolf._set_state("attack")
        wolf.attack_pending = True

        self.assertTrue(wolf.receive_distraction(300.0, 220.0, 4.0))

        self.assertEqual("investigating", wolf.awareness)
        self.assertEqual((300.0, 220.0), (wolf.distraction_x, wolf.distraction_y))
        self.assertEqual(4.0, wolf.distraction_timer)
        self.assertIsNone(wolf.last_seen_x)
        self.assertIsNone(wolf.last_seen_y)
        self.assertFalse(wolf.attack_pending)
        self.assertEqual("idle", wolf.state)

    def test_dead_animal_does_not_react_to_a_stone(self) -> None:
        bear = EnemyAI.create("bear", 100.0, 100.0)
        bear.take_damage(bear.max_hp)

        self.assertFalse(bear.receive_distraction(200.0, 200.0, 4.0))
        self.assertIsNone(bear.distraction_x)


if __name__ == "__main__":
    unittest.main()
