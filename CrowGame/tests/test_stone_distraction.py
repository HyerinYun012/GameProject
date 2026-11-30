from __future__ import annotations

import sys
import unittest
from pathlib import Path
from types import SimpleNamespace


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

    def test_distracted_animal_moves_toward_the_stone_instead_of_the_player(self) -> None:
        open_map = SimpleNamespace(
            resolve_movement=lambda x, y, dx, dy: (x + dx, y + dy)
        )
        player = SimpleNamespace(x=20.0, y=100.0, dead=False)
        wolf = EnemyAI.create("wolf", 100.0, 100.0)
        wolf.direction_row = 6
        wolf.receive_alert(player.x, player.y)
        wolf.receive_distraction(400.0, 100.0, 4.0)

        wolf.update(0.25, open_map, player, affinity=0)

        self.assertGreater(wolf.x, 100.0)
        self.assertEqual(100.0, wolf.y)
        self.assertEqual("investigating", wolf.awareness)
        self.assertEqual("walk", wolf.state)

    def test_animal_waits_at_the_impact_point_until_investigation_expires(self) -> None:
        open_map = SimpleNamespace(
            resolve_movement=lambda x, y, dx, dy: (x + dx, y + dy)
        )
        wolf = EnemyAI.create("wolf", 100.0, 100.0)
        wolf.receive_distraction(110.0, 100.0, 0.5)

        wolf.update(0.1, open_map, affinity=0)
        self.assertEqual((100.0, 100.0), (wolf.x, wolf.y))
        self.assertEqual("idle", wolf.state)
        self.assertEqual("investigating", wolf.awareness)

        wolf.update(0.5, open_map, affinity=0)
        self.assertEqual("unaware", wolf.awareness)
        self.assertIsNone(wolf.distraction_x)
        self.assertIsNone(wolf.distraction_y)

    def test_pack_alert_does_not_immediately_cancel_stone_investigation(self) -> None:
        wolf = EnemyAI.create("wolf", 100.0, 100.0)
        wolf.receive_distraction(400.0, 100.0, 4.0)

        wolf.receive_alert(20.0, 20.0)

        self.assertEqual("investigating", wolf.awareness)
        self.assertEqual((400.0, 100.0), (wolf.distraction_x, wolf.distraction_y))
        self.assertIsNone(wolf.last_seen_x)

    def test_direct_damage_overrides_a_stone_distraction(self) -> None:
        wolf = EnemyAI.create("wolf", 100.0, 100.0)
        wolf.receive_distraction(400.0, 100.0, 4.0)

        wolf.take_damage(5)
        wolf.receive_alert(20.0, 20.0)

        self.assertEqual("alerted", wolf.awareness)
        self.assertEqual((20.0, 20.0), (wolf.last_seen_x, wolf.last_seen_y))
        self.assertEqual(0.0, wolf.distraction_timer)
        self.assertIsNone(wolf.distraction_x)


if __name__ == "__main__":
    unittest.main()
