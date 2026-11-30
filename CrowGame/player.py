"""Player movement, health, stamina, animation, and rendering."""

from __future__ import annotations

import math
from typing import Callable

import pico2d as p2

try:
    from .animation_data import (
        ACTION_BODY_FRAMES,
        DEATH_FRAMES,
        HURT_FRAMES,
        IDLE_FRAMES,
        RUN_FRAMES,
        WALK_FRAMES,
    )
    from .game_config import (
        ACTION_STATES,
        CHARACTER_HEIGHT,
        CHARACTER_WIDTH,
        FRAME_HEIGHT,
        FRAME_WIDTH,
        MAX_HP,
        MAX_SP,
        SP_DRAIN_PER_SECOND,
        SP_RECOVERY_PER_SECOND,
        SP_RUN_RESTART_THRESHOLD,
        STATE_FPS,
        WINDOW_HEIGHT,
        WINDOW_WIDTH,
    )
    from .geometry import Rect, SpriteFrame, direction_from_vector
except ImportError:  # pragma: no cover - direct script execution support.
    from animation_data import (
        ACTION_BODY_FRAMES,
        DEATH_FRAMES,
        HURT_FRAMES,
        IDLE_FRAMES,
        RUN_FRAMES,
        WALK_FRAMES,
    )
    from game_config import (
        ACTION_STATES,
        CHARACTER_HEIGHT,
        CHARACTER_WIDTH,
        FRAME_HEIGHT,
        FRAME_WIDTH,
        MAX_HP,
        MAX_SP,
        SP_DRAIN_PER_SECOND,
        SP_RECOVERY_PER_SECOND,
        SP_RUN_RESTART_THRESHOLD,
        STATE_FPS,
        WINDOW_HEIGHT,
        WINDOW_WIDTH,
    )
    from geometry import Rect, SpriteFrame, direction_from_vector


class Player:
    WALK_SPEED = 150.0
    RUN_SPEED = 225.0

    def __init__(self, sprite_sheet: p2.Image) -> None:
        self.sprite_sheet = sprite_sheet
        self.x = WINDOW_WIDTH / 2
        self.y = 275.0  # feet position
        self.direction = "down"
        self.state = "idle"
        self.frame_index = 0
        self.frame_clock = 0.0
        self.dead = False
        self.max_hp = MAX_HP
        self.hp = self.max_hp
        self.max_sp = MAX_SP
        self.sp = self.max_sp
        self.stamina_exhausted = False

    def _frames_for_state(self) -> tuple[SpriteFrame, ...]:
        if self.state == "idle":
            return IDLE_FRAMES[self.direction]
        if self.state == "walk":
            return WALK_FRAMES[self.direction]
        if self.state == "run":
            return RUN_FRAMES[self.direction]
        if self.state == "hurt":
            return HURT_FRAMES[self.direction]
        if self.state in ("attack", "axe", "mine", "fish"):
            return ACTION_BODY_FRAMES[self.state][self.direction]
        if self.state == "death":
            return DEATH_FRAMES[self.direction]

        return IDLE_FRAMES[self.direction]

    def _set_state(self, state: str) -> None:
        if state == self.state:
            return
        self.state = state
        self.frame_index = 0
        self.frame_clock = 0.0

    def start_action(self, action: str) -> bool:
        if self.dead and action != "death":
            return False
        if action not in ACTION_STATES:
            return False
        self.dead = action == "death"
        self.state = action
        self.frame_index = 0
        self.frame_clock = 0.0
        return True

    def revive(self) -> None:
        self.dead = False
        self.hp = self.max_hp
        self._set_state("idle")

    def take_damage(self, amount: float) -> float:
        if amount <= 0 or self.dead:
            return 0.0
        previous_hp = self.hp
        self.hp = max(0.0, self.hp - amount)
        damage_taken = previous_hp - self.hp
        if self.hp <= 0:
            self.start_action("death")
        else:
            self.start_action("hurt")
        return damage_taken

    def restore_hp(self, amount: float) -> float:
        if amount <= 0 or self.dead:
            return 0.0
        previous_hp = self.hp
        self.hp = min(self.max_hp, self.hp + amount)
        return self.hp - previous_hp

    def update(
        self,
        dt: float,
        pressed: set[int],
        movement_resolver: Callable[[float, float, float, float], tuple[float, float]] | None = None,
        sp_recovery_multiplier: float = 1.0,
    ) -> None:
        running = False
        moved = False
        if self.sp <= 0:
            self.stamina_exhausted = True
        if self.state not in ACTION_STATES:
            dx = float(p2.SDLK_d in pressed) - float(p2.SDLK_a in pressed)
            dy = float(p2.SDLK_w in pressed) - float(p2.SDLK_s in pressed)
            moving = dx != 0.0 or dy != 0.0
            if moving:
                if dx and dy:
                    scale = 1.0 / math.sqrt(2.0)
                    dx *= scale
                    dy *= scale
                self.direction = direction_from_vector(dx, dy, self.direction)

                run_requested = (
                    p2.SDLK_LSHIFT in pressed or p2.SDLK_RSHIFT in pressed
                )
                running = (
                    run_requested
                    and not self.stamina_exhausted
                    and self.sp > 0
                )
                speed = self.RUN_SPEED if running else self.WALK_SPEED
                move_x = dx * speed * dt
                move_y = dy * speed * dt
                previous_x, previous_y = self.x, self.y
                if movement_resolver is None:
                    self.x += move_x
                    self.y += move_y
                    self.x = max(CHARACTER_WIDTH / 2, min(WINDOW_WIDTH - CHARACTER_WIDTH / 2, self.x))
                    self.y = max(155.0, min(WINDOW_HEIGHT - CHARACTER_HEIGHT - 15.0, self.y))
                else:
                    self.x, self.y = movement_resolver(self.x, self.y, move_x, move_y)
                moved = not (
                    math.isclose(self.x, previous_x)
                    and math.isclose(self.y, previous_y)
                )
                self._set_state("run" if running else "walk")
            else:
                self._set_state("idle")

        if running and moved:
            self.sp = max(0.0, self.sp - SP_DRAIN_PER_SECOND * dt)
            if self.sp <= 0:
                self.stamina_exhausted = True
        elif self.state in ("idle", "walk"):
            recovery = (
                SP_RECOVERY_PER_SECOND
                * max(sp_recovery_multiplier, 0.0)
                * dt
            )
            self.sp = min(self.max_sp, self.sp + recovery)
            if self.stamina_exhausted and self.sp >= SP_RUN_RESTART_THRESHOLD:
                self.stamina_exhausted = False

        self._advance_animation(dt)

    def _advance_animation(self, dt: float) -> None:
        frames = self._frames_for_state()
        if len(frames) <= 1:
            self.frame_index = 0
            return
        self.frame_clock += dt
        frame_duration = 1.0 / STATE_FPS[self.state]
        while self.frame_clock >= frame_duration:
            self.frame_clock -= frame_duration
            next_index = self.frame_index + 1
            if next_index < len(frames):
                self.frame_index = next_index
                continue
            if self.state == "death":
                self.frame_index = len(frames) - 1
                self.frame_clock = 0.0
                break
            if self.state in ACTION_STATES:
                self.state = "idle"
                self.frame_index = 0
                self.frame_clock = 0.0
                break
            self.frame_index = 0

    def draw(
        self,
        x: float | None = None,
        y: float | None = None,
        display_scale: float = 1.0,
    ) -> None:
        frame = self._frame_for_draw()
        source_bottom = self.sprite_sheet.h - frame.top - FRAME_HEIGHT
        offset_x, offset_y, rotation = self._state_transform()
        draw_x = self.x if x is None else x
        draw_y = self.y if y is None else y
        self.sprite_sheet.clip_composite_draw(
            frame.left,
            source_bottom,
            FRAME_WIDTH,
            FRAME_HEIGHT,
            rotation,
            frame.flip,
            draw_x + offset_x * display_scale,
            draw_y + (CHARACTER_HEIGHT / 2 + offset_y) * display_scale,
            CHARACTER_WIDTH * display_scale,
            CHARACTER_HEIGHT * display_scale,
        )

    def draw_sleeping(self, bedding: Rect) -> None:
        # Use the head and shoulder of a lying frame so the blanket covers the body.
        frame = DEATH_FRAMES["right"][-1]
        crop_width, crop_height = 26, 31
        head_width = bedding.width * 0.25
        self.sprite_sheet.clip_composite_draw(
            frame.left + 44,
            self.sprite_sheet.h - frame.top - 40 - crop_height,
            crop_width,
            crop_height,
            math.radians(23),
            frame.flip,
            bedding.cx + bedding.width * 0.19,
            bedding.cy + bedding.height * 0.20,
            head_width,
            head_width * crop_height / crop_width,
        )

    def _frame_for_draw(self) -> SpriteFrame:
        if self.state == "fish":
            # Fishing phases animate the equipped rod only. Reusing one idle
            # body frame prevents the character from leaning or stepping while
            # the rod follows its four authored arc positions.
            return IDLE_FRAMES[self.direction][0]
        frames = self._frames_for_state()
        return frames[min(self.frame_index, len(frames) - 1)]

    def _state_transform(self) -> tuple[float, float, float]:
        """Author side-action recoil; hurt/death motion lives in the v26 sheet."""
        if (
            self.state in ("attack", "axe", "mine")
            and self.direction in ("left", "right")
        ):
            phase = min(self.frame_index, 3)
            side = 1.0 if self.direction == "right" else -1.0
            offset_x = (-5.0, 1.0, 10.0, 2.0)[phase] * side
            offset_y = (0.0, 3.0, -4.0, 0.0)[phase]
            rotation = (-0.08, 0.04, 0.13, 0.0)[phase] * side
            return offset_x, offset_y, rotation
        return 0.0, 0.0, 0.0

