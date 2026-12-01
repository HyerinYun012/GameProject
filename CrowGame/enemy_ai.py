"""Enemy behavior, perception, movement, and animation state."""

from __future__ import annotations

import math
from dataclasses import dataclass

try:
    from .game_config import (
        AFFINITY_MAX,
        AFFINITY_NEAR_FRIENDLY,
        AI_ALERT_REFRESH_SECONDS,
        AI_SENSES,
        ANIMAL_ANIMATIONS,
        ANIMAL_CORPSE_HOLD_SECONDS,
        ANIMAL_PATROL_RADII,
        ANIMAL_STATS,
        STONE_DISTRACTION_ARRIVAL_TILES,
        WORLD_TILE_SIZE,
    )
    from .map_system import MapData
except ImportError:  # pragma: no cover - direct script execution support.
    from game_config import (
        AFFINITY_MAX,
        AFFINITY_NEAR_FRIENDLY,
        AI_ALERT_REFRESH_SECONDS,
        AI_SENSES,
        ANIMAL_ANIMATIONS,
        ANIMAL_CORPSE_HOLD_SECONDS,
        ANIMAL_PATROL_RADII,
        ANIMAL_STATS,
        STONE_DISTRACTION_ARRIVAL_TILES,
        WORLD_TILE_SIZE,
    )
    from map_system import MapData


_GROUND_WALK_STALL_SECONDS = 0.12


@dataclass(slots=True)
class EnemyAI:
    animal: str
    x: float
    y: float
    home_x: float
    home_y: float
    hp: int
    max_hp: int
    state: str = "idle"
    direction_row: int = 0
    frame_index: int = 0
    frame_clock: float = 0.0
    patrol_clock: float = 0.0
    attack_cooldown: float = 0.0
    attack_pending: bool = False
    provoked_timer: float = 0.0
    awareness: str = "unaware"
    suspicion_timer: float = 0.0
    last_seen_x: float | None = None
    last_seen_y: float | None = None
    search_clock: float = 0.0
    search_timer: float = 0.0
    alert_refresh: float = 0.0
    just_alerted: bool = False
    flight_clock: float = 0.0
    distraction_x: float | None = None
    distraction_y: float | None = None
    distraction_timer: float = 0.0
    death_elapsed: float = 0.0
    crow_death_dive: float = 0.0
    _walk_stall_seconds: float = 0.0

    @classmethod
    def create(cls, animal: str, x: float, y: float) -> "EnemyAI":
        max_hp = int(ANIMAL_STATS[animal]["hp"])
        return cls(animal, x, y, x, y, max_hp, max_hp)

    @property
    def alive(self) -> bool:
        return self.hp > 0

    @property
    def death_animation_seconds(self) -> float:
        frame_count, fps, _loops = ANIMAL_ANIMATIONS[self.animal]["death"]
        return frame_count / fps

    @property
    def corpse_expired(self) -> bool:
        return (
            not self.alive
            and self.death_elapsed
            >= self.death_animation_seconds + ANIMAL_CORPSE_HOLD_SECONDS
        )

    def advance_death(self, dt: float) -> None:
        if self.alive or self.corpse_expired:
            return
        self.death_elapsed += dt
        frame_count, fps, _loops = ANIMAL_ANIMATIONS[self.animal]["death"]
        self.frame_index = min(int(self.death_elapsed * fps), frame_count - 1)

    @property
    def crow_dive_fraction(self) -> float:
        if self.animal != "crow" or self.state != "attack":
            return 0.0
        frame_count, fps, _loops = ANIMAL_ANIMATIONS["crow"]["attack"]
        progress = min(self.frame_index + self.frame_clock * fps, frame_count - 1)
        return math.sin(math.pi * progress / (frame_count - 1))

    @property
    def display_size(self) -> float:
        return float(ANIMAL_STATS[self.animal]["size"])

    @property
    def hit_center(self) -> tuple[float, float]:
        return self.x, self.y + self.display_size * 0.42

    @property
    def hit_radius(self) -> float:
        return float(ANIMAL_STATS[self.animal]["hit_radius"])

    def _set_state(self, state: str) -> None:
        if self.state == state:
            return
        self.state = state
        self.frame_index = 0
        self.frame_clock = 0.0
        self._walk_stall_seconds = 0.0

    def _clear_distraction(self) -> None:
        self.distraction_x = None
        self.distraction_y = None
        self.distraction_timer = 0.0
        if self.awareness == "investigating":
            self.awareness = "unaware"

    def take_damage(self, amount: int) -> int:
        if amount <= 0 or not self.alive:
            return 0
        previous = self.hp
        self.hp = max(0, self.hp - amount)
        if not self.alive:
            self.crow_death_dive = self.crow_dive_fraction
        self._clear_distraction()
        self.attack_pending = False
        self.just_alerted = False
        self._set_state("death" if self.hp == 0 else "hurt")
        return previous - self.hp

    def _face_vector(self, dx: float, dy: float) -> None:
        if math.hypot(dx, dy) <= 0.01:
            return
        angle = math.atan2(dy, dx)
        sector = round(angle / (math.pi / 4.0)) % 8
        self.direction_row = (sector + 2) % 8

    def _forward_vector(self) -> tuple[float, float]:
        directions = (
            (0.0, -1.0),
            (math.sqrt(0.5), -math.sqrt(0.5)),
            (1.0, 0.0),
            (math.sqrt(0.5), math.sqrt(0.5)),
            (0.0, 1.0),
            (-math.sqrt(0.5), math.sqrt(0.5)),
            (-1.0, 0.0),
            (-math.sqrt(0.5), -math.sqrt(0.5)),
        )
        return directions[self.direction_row % 8]

    def _can_see_player(self, player: Player) -> bool:
        if player.dead or not self.alive:
            return False
        senses = AI_SENSES[self.animal]
        dx = player.x - self.x
        dy = player.y - self.y
        distance = math.hypot(dx, dy)
        max_chase = senses["max_chase_tiles"] * WORLD_TILE_SIZE
        if self.provoked_timer > 0:
            return distance <= max_chase
        if distance > senses["vision_tiles"] * WORLD_TILE_SIZE:
            return False
        if distance <= 0.01:
            return True
        forward_x, forward_y = self._forward_vector()
        alignment = (dx * forward_x + dy * forward_y) / distance
        half_angle = math.radians(senses["vision_angle"] / 2.0)
        return alignment >= math.cos(half_angle)

    def receive_alert(self, x: float, y: float) -> None:
        if not self.alive or self.distraction_timer > 0.0:
            return
        self.last_seen_x = x
        self.last_seen_y = y
        self.awareness = "alerted"
        self.suspicion_timer = AI_SENSES[self.animal]["confirm_seconds"]
        self.search_timer = AI_SENSES[self.animal]["search_seconds"]
        self.search_clock = 0.0

    def receive_distraction(self, x: float, y: float, duration: float) -> bool:
        if not self.alive or duration <= 0.0:
            return False
        self.distraction_x = x
        self.distraction_y = y
        self.distraction_timer = duration
        self.awareness = "investigating"
        self.suspicion_timer = 0.0
        self.last_seen_x = None
        self.last_seen_y = None
        self.search_clock = 0.0
        self.search_timer = 0.0
        self.alert_refresh = 0.0
        self.attack_pending = False
        if self.state == "attack":
            self._set_state("idle")
        return True

    def _chase_target(self, target_x: float, target_y: float) -> tuple[float, float]:
        max_distance = AI_SENSES[self.animal]["max_chase_tiles"] * WORLD_TILE_SIZE
        dx = target_x - self.home_x
        dy = target_y - self.home_y
        distance = math.hypot(dx, dy)
        if distance <= max_distance or distance <= 0.01:
            return target_x, target_y
        return (
            self.home_x + dx / distance * max_distance,
            self.home_y + dy / distance * max_distance,
        )

    def _move_toward(
        self, target_x: float, target_y: float, dt: float, map_data: MapData,
        *, follow_path: bool = False,
    ) -> None:
        if dt <= 0.0:
            return
        dx = target_x - self.x
        dy = target_y - self.y
        distance = math.hypot(dx, dy)
        if self.animal == "crow":
            stop_distance = 2.0
        else:
            # A patrol target keeps moving. A fixed arrival radius makes the
            # animal stop and start again whenever it catches up to the path.
            stop_distance = 0.0 if follow_path else 12.0
        if distance <= stop_distance:
            if self.animal == "crow":
                # The patrol target itself moves a small amount every frame.
                # Switching to idle whenever the crow catches that point makes
                # the renderer alternate between two different sprite sheets,
                # which looks like a rapid blink. Snap the final tiny distance
                # and keep the continuous flight cycle instead.
                if distance > 0.01:
                    self.x = target_x
                    self.y = target_y
                    self._face_vector(dx, dy)
                self._set_state("walk")
            elif not follow_path:
                self._set_state("idle")
            return
        speed = float(ANIMAL_STATS[self.animal]["speed"])
        travel_distance = min(speed * dt, distance)
        move_x = dx / distance * travel_distance
        move_y = dy / distance * travel_distance
        if self.animal == "crow":
            # Crows fly over ground props and collision tiles; resolving them
            # like walking animals makes the patrol visibly snag on scenery.
            next_x, next_y = self.x + move_x, self.y + move_y
        else:
            next_x, next_y = map_data.resolve_movement(
                self.x, self.y, move_x, move_y
            )
        moved_x = next_x - self.x
        moved_y = next_y - self.y
        self.x, self.y = next_x, next_y
        if math.hypot(moved_x, moved_y) > 0.01:
            self._walk_stall_seconds = 0.0
            self._face_vector(moved_x, moved_y)
            self._set_state("walk")
        elif self.animal == "crow":
            self._set_state("idle")
        elif self.state == "walk":
            # A ground collision can stop one update on the way past a corner.
            # Keep the current walk cycle until the animal is actually stuck.
            self._walk_stall_seconds += dt
            if self._walk_stall_seconds >= _GROUND_WALK_STALL_SECONDS:
                self._set_state("idle")

    def update(
        self,
        dt: float,
        map_data: MapData,
        player: Player | None = None,
        affinity: int = AFFINITY_MAX,
        camera_zoom: float = 1.0,
    ) -> float:
        del camera_zoom  # Perception is defined in world tiles, not zoomed pixels.
        if not self.alive:
            self.advance_death(dt)
            return 0.0
        self.attack_cooldown = max(0.0, self.attack_cooldown - dt)
        self.provoked_timer = max(0.0, self.provoked_timer - dt)
        self.alert_refresh = max(0.0, self.alert_refresh - dt)
        self.distraction_timer = max(0.0, self.distraction_timer - dt)
        if self.distraction_timer <= 0.0 and self.distraction_x is not None:
            self._clear_distraction()
        self.just_alerted = False
        if self.animal == "crow":
            self.flight_clock += dt

        investigating = (
            self.distraction_timer > 0.0
            and self.distraction_x is not None
            and self.distraction_y is not None
        )
        ignores_player = affinity >= AFFINITY_NEAR_FRIENDLY
        if ignores_player:
            if not investigating:
                self.awareness = "unaware"
            self.suspicion_timer = 0.0
            self.last_seen_x = None
            self.last_seen_y = None
            self.search_clock = 0.0
            self.search_timer = 0.0
            self.alert_refresh = 0.0
            self.provoked_timer = 0.0
            self.attack_pending = False
            if self.state == "attack":
                self._set_state("idle")

        state_before = self.state
        if state_before in ("hurt", "attack"):
            self._advance_animation(dt)
            if (
                state_before == "attack"
                and self.attack_pending
                and (self.frame_index >= 2 or self.state != "attack")
            ):
                self.attack_pending = False
                return float(ANIMAL_STATS[self.animal]["attack_damage"])
            return 0.0

        sees_player = (
            not investigating
            and not ignores_player
            and player is not None
            and self._can_see_player(player)
        )
        senses = AI_SENSES[self.animal]
        if sees_player and player is not None:
            self.last_seen_x = player.x
            self.last_seen_y = player.y
            self.search_timer = senses["search_seconds"]
            if self.awareness in ("unaware", "searching"):
                self.awareness = "suspicious"
                self.suspicion_timer = 0.0
            if self.awareness == "suspicious":
                self.suspicion_timer += dt
                if self.suspicion_timer >= senses["confirm_seconds"]:
                    self.awareness = "alerted"
                    self.just_alerted = True
                    self.alert_refresh = AI_ALERT_REFRESH_SECONDS
            elif self.awareness == "alerted" and self.alert_refresh <= 0:
                self.just_alerted = True
                self.alert_refresh = AI_ALERT_REFRESH_SECONDS
        elif self.awareness == "suspicious":
            self.suspicion_timer = max(0.0, self.suspicion_timer - dt * 2.0)
            if self.suspicion_timer <= 0:
                self.awareness = "unaware"

        if investigating:
            assert self.distraction_x is not None
            assert self.distraction_y is not None
            target_x, target_y = self._chase_target(
                self.distraction_x, self.distraction_y
            )
            distance_to_target = math.hypot(
                target_x - self.x, target_y - self.y
            )
            arrival_distance = STONE_DISTRACTION_ARRIVAL_TILES * WORLD_TILE_SIZE
            if distance_to_target > arrival_distance:
                self._move_toward(target_x, target_y, dt, map_data)
            else:
                self._face_vector(target_x - self.x, target_y - self.y)
                self._set_state("idle")
        elif self.awareness == "suspicious" and player is not None:
            self._face_vector(player.x - self.x, player.y - self.y)
            self._set_state("idle")
        elif self.awareness == "alerted" and self.last_seen_x is not None and self.last_seen_y is not None:
            target_x, target_y = self._chase_target(self.last_seen_x, self.last_seen_y)
            distance_to_target = math.hypot(target_x - self.x, target_y - self.y)
            if sees_player and player is not None:
                self._face_vector(player.x - self.x, player.y - self.y)
                attack_range = float(ANIMAL_STATS[self.animal]["attack_range"])
                if math.hypot(player.x - self.x, player.y - self.y) <= attack_range:
                    if self.attack_cooldown <= 0:
                        self._set_state("attack")
                        self.attack_pending = True
                        self.attack_cooldown = float(
                            ANIMAL_STATS[self.animal]["attack_cooldown"]
                        )
                    else:
                        self._set_state("idle")
                else:
                    self._move_toward(target_x, target_y, dt, map_data)
            elif distance_to_target > 24.0:
                self._move_toward(target_x, target_y, dt, map_data)
            else:
                self.awareness = "searching"
                self.search_clock = 0.0
                self._set_state("idle")
        elif self.awareness == "searching" and self.last_seen_x is not None and self.last_seen_y is not None:
            self.search_timer = max(0.0, self.search_timer - dt)
            self.search_clock += dt
            if self.search_timer <= 0:
                self.awareness = "unaware"
                self.last_seen_x = None
                self.last_seen_y = None
            else:
                radius = senses["search_tiles"] * WORLD_TILE_SIZE
                target_x = self.last_seen_x + math.cos(self.search_clock * 1.4) * radius
                target_y = self.last_seen_y + math.sin(self.search_clock * 1.4) * radius
                target_x, target_y = self._chase_target(target_x, target_y)
                self._move_toward(target_x, target_y, dt, map_data)
        elif self.animal == "bear" and not (
            AFFINITY_NEAR_FRIENDLY <= affinity < AFFINITY_MAX
        ):
            if math.hypot(self.home_x - self.x, self.home_y - self.y) > 16.0:
                self._move_toward(self.home_x, self.home_y, dt, map_data)
            else:
                self._set_state("idle")
        else:
            self.patrol_clock += dt
            radius_x, radius_y = ANIMAL_PATROL_RADII[self.animal]
            if self.animal == "crow":
                # Chase a point ahead on one smooth ellipse instead of catching
                # and stopping on a slowly drifting target every few frames.
                patrol_angle = self.patrol_clock * 0.46 + 0.85
                target_x = self.home_x + math.cos(patrol_angle) * radius_x
                target_y = self.home_y + math.sin(patrol_angle) * radius_y
            else:
                target_x = self.home_x + math.cos(self.patrol_clock * 0.65) * radius_x
                target_y = self.home_y + math.sin(self.patrol_clock * 0.47) * radius_y
            self._move_toward(target_x, target_y, dt, map_data, follow_path=True)
        self._advance_animation(dt)
        return 0.0

    def _advance_animation(self, dt: float) -> None:
        frame_count, fps, loops = ANIMAL_ANIMATIONS[self.animal][self.state]
        self.frame_clock += dt
        frame_duration = 1.0 / fps
        while self.frame_clock >= frame_duration:
            self.frame_clock -= frame_duration
            if self.frame_index + 1 < frame_count:
                self.frame_index += 1
                continue
            if loops:
                self.frame_index = 0
            elif self.state in ("hurt", "attack"):
                self._set_state("idle")
            else:
                self.frame_index = frame_count - 1
                self.frame_clock = 0.0
            break

