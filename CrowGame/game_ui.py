"""Inventory, crafting, equipment, and HUD presentation."""

from __future__ import annotations

import ctypes
from pathlib import Path

import pico2d as p2

try:
    from .animation_data import CUSTOM_SIDE_TOOL_PATHS
    from .game_config import (
        ASSET_DIR,
        GENERATED_ICON_DIR,
        HELD_STONE_AXE_MOTION,
        HELD_TOOL_ICON_PATHS,
        NORTH_FACING_DIRECTIONS,
        WEST_FACING_DIRECTIONS,
        WINDOW_HEIGHT,
        WINDOW_WIDTH,
    )
    from .game_model import CRAFTING_RECIPES, ITEMS, CraftingRecipe, InventoryModel, SlotRef
    from .geometry import Rect
    from .player import Player
    from .world_objects import DragState
except ImportError:  # pragma: no cover - direct script execution support.
    from animation_data import CUSTOM_SIDE_TOOL_PATHS
    from game_config import (
        ASSET_DIR,
        GENERATED_ICON_DIR,
        HELD_STONE_AXE_MOTION,
        HELD_TOOL_ICON_PATHS,
        NORTH_FACING_DIRECTIONS,
        WEST_FACING_DIRECTIONS,
        WINDOW_HEIGHT,
        WINDOW_WIDTH,
    )
    from game_model import CRAFTING_RECIPES, ITEMS, CraftingRecipe, InventoryModel, SlotRef
    from geometry import Rect
    from player import Player
    from world_objects import DragState


class GameUI:
    HUD_COLUMN_LEFT = 12
    HUD_COLUMN_RIGHT = 216
    HUD_CLOCK_LEFT = WINDOW_WIDTH - 164
    HUD_TOP = WINDOW_HEIGHT - 10
    INVENTORY_RECT = Rect(WINDOW_WIDTH / 2, 405, 630, 420)
    CRAFTING_RECT = Rect(WINDOW_WIDTH / 2, 370, 1140, 590)
    HOTBAR_RECT = Rect(WINDOW_WIDTH / 2, 87, 520, 173)
    TOOL_PANEL_RECT = Rect(1068, 76, 132, 131)
    ARMOR_PANEL_RECT = Rect(1207, 76, 132, 127)

    INVENTORY_SOURCE_CENTERS = (
        (294, 313), (534, 313), (774, 313), (1014, 313), (1255, 313),
        (294, 546), (534, 546), (774, 546), (1014, 546), (1255, 546),
        (294, 782), (534, 782), (774, 782), (1014, 782), (1255, 782),
    )
    HOTBAR_SOURCE_X = (420, 755, 1089, 1423, 1760)

    HEART_POTION_ICON = (
        "....CCCC....",
        "...CccccC...",
        "...CCCCCC...",
        "....IwwI....",
        "...Iw..wI...",
        "..IwwrrrwI..",
        ".IwrhhrhhrI.",
        ".IwrhhhhhrI.",
        ".IrrrhhhrrI.",
        ".IdrrrhrrdI.",
        "..IdrrrrdI..",
        "...IIIIII...",
    )
    RUNNER_ICON = (
        "........yy..",
        ".......yYYy.",
        "........yy..",
        "......yy..y.",
        ".....yYy.yy.",
        ".ss.yyYYyy..",
        "...yy.yy....",
        "......yyy...",
        ".s...yy.yy..",
        "....yy...y..",
        "..yyy....y..",
        ".........yy.",
    )
    FAST_FORWARD_ICON = (
        "YY...YY....",
        ".YY...YY...",
        "..YY...YY..",
        "...YY...YY.",
        "....YY...YY",
        "...YY...YY.",
        "..YY...YY..",
        ".YY...YY...",
        "YY...YY....",
    )
    PAUSE_ICON = ("YY..YY",) * 8
    PLAY_ICON = (
        "Y.....",
        "YYY...",
        "YYYYY.",
        "YYYYYY",
        "YYYYYY",
        "YYYYY.",
        "YYY...",
        "Y.....",
    )
    HUD_ICON_COLORS = {
        "C": (155, 95, 50),
        "c": (239, 184, 112),
        "I": (191, 135, 134),
        "w": (251, 204, 189),
        "r": (207, 57, 76),
        "h": (255, 230, 222),
        "d": (147, 36, 55),
        "y": (241, 181, 75),
        "Y": (255, 232, 158),
        "s": (144, 109, 64),
    }

    def __init__(self, model: InventoryModel) -> None:
        self.model = model
        self.inventory_image = p2.load_image(str(ASSET_DIR / "inventory.png"))
        self.hotbar_image = p2.load_image(str(ASSET_DIR / "hotbar.png"))
        self.tool_image = p2.load_image(str(ASSET_DIR / "tool.png"))
        self.armor_image = p2.load_image(str(ASSET_DIR / "armor.png"))
        self.item_images: dict[str, p2.Image] = {}
        self.held_item_images: dict[str, p2.Image] = {}
        for item_id, definition in ITEMS.items():
            thumbnail = GENERATED_ICON_DIR / definition.icon_filename
            source = thumbnail if thumbnail.exists() else ASSET_DIR / definition.icon_filename
            self.item_images[item_id] = p2.load_image(str(source))
            held_source = HELD_TOOL_ICON_PATHS.get(item_id, source)
            self.held_item_images[item_id] = p2.load_image(str(held_source))

        font_regular = Path("C:/Windows/Fonts/malgun.ttf")
        font_bold = Path("C:/Windows/Fonts/malgunbd.ttf")
        self.font_small = p2.load_font(str(font_regular), 15)
        self.font = p2.load_font(str(font_bold), 18)
        self.font_title = p2.load_font(str(font_bold), 23)
        self.font_lobby_title = p2.load_font(str(font_bold), 60)
        self.font_lobby_button = p2.load_font(str(font_bold), 30)

    @staticmethod
    def _source_to_screen(panel: Rect, source_w: float, source_h: float, sx: float, sy: float) -> tuple[float, float]:
        x = panel.left + panel.width * (sx / source_w)
        y = panel.top - panel.height * (sy / source_h)
        return x, y

    def inventory_slots(self) -> list[tuple[SlotRef, Rect]]:
        result: list[tuple[SlotRef, Rect]] = []
        for index, (sx, sy) in enumerate(self.INVENTORY_SOURCE_CENTERS):
            x, y = self._source_to_screen(self.INVENTORY_RECT, 1536, 1024, sx, sy)
            result.append((SlotRef.inventory(index), Rect(x, y, 78, 78)))
        return result

    def hotbar_slots(self) -> list[tuple[SlotRef, Rect]]:
        result: list[tuple[SlotRef, Rect]] = []
        for index, sx in enumerate(self.HOTBAR_SOURCE_X):
            x, y = self._source_to_screen(self.HOTBAR_RECT, 2172, 724, sx, 376)
            result.append((SlotRef.hotbar(index), Rect(x, y, 62, 62)))
        return result

    def equipment_slots(self) -> list[tuple[SlotRef, Rect]]:
        return [
            (SlotRef.tool(), Rect(self.TOOL_PANEL_RECT.cx, 70, 78, 78)),
            (SlotRef.armor(), Rect(self.ARMOR_PANEL_RECT.cx, 70, 78, 78)),
        ]

    def crafting_cards(self) -> list[tuple[CraftingRecipe, Rect]]:
        cards: list[tuple[CraftingRecipe, Rect]] = []
        card_width = 532.0
        card_height = 69.0
        for index, recipe in enumerate(CRAFTING_RECIPES):
            column = index % 2
            row = index // 2
            left = self.CRAFTING_RECT.left + 16 + column * 560
            top = self.CRAFTING_RECT.top - 61 - row * 73
            cards.append(
                (
                    recipe,
                    Rect(
                        left + card_width / 2,
                        top - card_height / 2,
                        card_width,
                        card_height,
                    ),
                )
            )
        return cards

    def crafting_recipe_at(self, x: float, y: float) -> CraftingRecipe | None:
        for recipe, rect in self.crafting_cards():
            if rect.contains(x, y):
                return recipe
        return None

    def slot_at(self, x: float, y: float, inventory_open: bool) -> SlotRef | None:
        groups: list[list[tuple[SlotRef, Rect]]] = []
        if inventory_open:
            groups.append(self.inventory_slots())
        groups.extend((self.hotbar_slots(), self.equipment_slots()))
        for group in groups:
            for ref, rect in group:
                if rect.contains(x, y):
                    return ref
        return None

    def draw(
        self,
        inventory_open: bool,
        crafting_open: bool,
        drag: DragState | None,
        toast: str,
        toast_error: bool,
        hovered_slot: SlotRef | None,
        mouse_x: float,
        mouse_y: float,
    ) -> None:
        self.hotbar_image.draw(
            self.HOTBAR_RECT.cx,
            self.HOTBAR_RECT.cy,
            self.HOTBAR_RECT.width,
            self.HOTBAR_RECT.height,
        )
        self.tool_image.draw(
            self.TOOL_PANEL_RECT.cx,
            self.TOOL_PANEL_RECT.cy,
            self.TOOL_PANEL_RECT.width,
            self.TOOL_PANEL_RECT.height,
        )
        self.armor_image.draw(
            self.ARMOR_PANEL_RECT.cx,
            self.ARMOR_PANEL_RECT.cy,
            self.ARMOR_PANEL_RECT.width,
            self.ARMOR_PANEL_RECT.height,
        )

        skip = self.model.canonical_ref(drag.source) if drag else None
        for ref, rect in self.hotbar_slots():
            self._draw_stack(ref, rect, skip)
        for ref, rect in self.equipment_slots():
            self._draw_stack(ref, rect, skip)

        if inventory_open:
            self.inventory_image.draw(
                self.INVENTORY_RECT.cx,
                self.INVENTORY_RECT.cy,
                self.INVENTORY_RECT.width,
                self.INVENTORY_RECT.height,
            )
            self.font_title.draw(self.INVENTORY_RECT.left + 74, self.INVENTORY_RECT.top - 28, "INVENTORY", (255, 226, 166))
            for ref, rect in self.inventory_slots():
                self._draw_stack(ref, rect, skip)

        if crafting_open:
            self._draw_crafting()

        armor = self.model.armor_slot
        if armor is not None and armor.durability is not None:
            armor_status = f"내구 {armor.durability}/{armor.definition.max_durability}"
            self.font_small.draw(1144, 17, armor_status, (235, 242, 255))

        if drag:
            self.item_images[drag.item_id].draw(drag.x, drag.y, 70, 70)
        if hovered_slot is not None:
            self._draw_durability_tooltip(hovered_slot, mouse_x, mouse_y)
        if toast:
            self._draw_toast(toast, toast_error)

    @staticmethod
    def measure_text_width(font: p2.Font, text: str) -> int:
        width = ctypes.c_int()
        p2.TTF_SizeUTF8(font.font, text.encode("utf-8"), ctypes.byref(width), None)
        return width.value

    def _draw_toast(self, text: str, error: bool) -> None:
        padding = 24
        line_height = 26
        center_x = WINDOW_WIDTH / 2
        available_half_width = min(
            center_x - self.HUD_COLUMN_RIGHT, self.HUD_CLOCK_LEFT - center_x
        ) - 12
        max_text_width = 2 * (available_half_width - padding)
        text_width = self.measure_text_width(self.font, text)
        lines = [(text, text_width)]
        if text_width > max_text_width:
            lines = []
            line, line_width = "", 0
            for word in text.split():
                candidate = f"{line} {word}" if line else word
                candidate_width = self.measure_text_width(self.font, candidate)
                if line and candidate_width > max_text_width:
                    lines.append((line, line_width))
                    line, line_width = word, self.measure_text_width(self.font, word)
                else:
                    line, line_width = candidate, candidate_width
            lines.append((line, line_width))

        panel_height = len(lines) * line_height + 18
        panel = Rect(
            center_x,
            self.HUD_TOP - panel_height / 2,
            max(width for _, width in lines) + 2 * padding,
            panel_height,
        )
        self.draw_hud_panel(panel.left, panel.bottom, panel.right, panel.top)
        color = (255, 125, 115) if error else (255, 237, 176)
        first_line_y = panel.cy + (len(lines) - 1) * line_height / 2 + 1
        for index, (line, width) in enumerate(lines):
            self.font.draw(
                panel.cx - width / 2, first_line_y - index * line_height, line, color
            )

    def _draw_crafting(self) -> None:
        panel = self.CRAFTING_RECT
        p2.draw_rectangle(
            panel.left - 5,
            panel.bottom - 5,
            panel.right + 5,
            panel.top + 5,
            113,
            76,
            39,
            248,
            True,
        )
        p2.draw_rectangle(
            panel.left,
            panel.bottom,
            panel.right,
            panel.top,
            43,
            29,
            23,
            246,
            True,
        )
        self.font_title.draw(panel.left + 22, panel.top - 37, "CRAFTING", (255, 226, 166))
        self.font_small.draw(
            panel.right - 225,
            panel.top - 34,
            "C 닫기 · 카드 클릭 제작",
            (226, 207, 166),
        )

        for recipe, card in self.crafting_cards():
            ready = self.model.has_recipe_ingredients(recipe)
            border = (89, 157, 83) if ready else (126, 84, 50)
            p2.draw_rectangle(
                card.left,
                card.bottom,
                card.right,
                card.top,
                *border,
                255,
                True,
            )
            p2.draw_rectangle(
                card.left + 2,
                card.bottom + 2,
                card.right - 2,
                card.top - 2,
                68,
                43,
                29,
                248,
                True,
            )
            self.item_images[recipe.output_item_id].draw(
                card.left + 38, card.cy, 54, 54
            )
            self.font.draw(
                card.left + 76,
                card.top - 25,
                recipe.output.label,
                (255, 228, 174),
            )
            status = "제작 가능" if ready else "재료 부족"
            status_color = (116, 232, 112) if ready else (255, 104, 96)
            self.font_small.draw(card.right - 82, card.top - 23, status, status_color)
            for ingredient_index, (item_id, needed) in enumerate(recipe.ingredients):
                owned = self.model.item_count(item_id)
                enough = owned >= needed
                text_color = (117, 235, 112) if enough else (255, 105, 98)
                self.font_small.draw(
                    card.left + 76 + ingredient_index * 135,
                    card.bottom + 12,
                    f"{ITEMS[item_id].label} {needed}/{owned}",
                    text_color,
                )

    @staticmethod
    def draw_hud_panel(left: float, bottom: float, right: float, top: float) -> None:
        rim = (112, 85, 52)
        inset = (21, 27, 24)
        p2.draw_rectangle(left + 2, bottom, right - 2, top, *rim, 255, True)
        p2.draw_rectangle(left, bottom + 2, right, top - 2, *rim, 255, True)
        p2.draw_rectangle(left + 2, bottom + 2, right - 2, top - 2, *inset, 255, True)
        for start, end in ((left + 2, left + 9), (right - 9, right - 2)):
            p2.draw_rectangle(start, top, end, top, 193, 152, 89, 255, True)
            p2.draw_rectangle(start, bottom, end, bottom, 154, 117, 68, 255, True)

    @classmethod
    def draw_hud_icon(cls, icon: tuple[str, ...], cx: float, cy: float) -> None:
        pixel_size = 2
        left = cx - len(icon[0]) * pixel_size / 2
        top = cy + len(icon) * pixel_size / 2 - 1
        for row_index, row in enumerate(icon):
            y = top - row_index * pixel_size
            for column_index, shade in enumerate(row):
                if shade == ".":
                    continue
                x = left + column_index * pixel_size
                p2.draw_rectangle(
                    x,
                    y - pixel_size + 1,
                    x + pixel_size - 1,
                    y,
                    *cls.HUD_ICON_COLORS[shade],
                    255,
                    True,
                )

    def draw_status_bars(self, player: Player) -> None:
        def draw_bar(
            icon: tuple[str, ...],
            bottom: float,
            ratio: float,
            fill_color: tuple[int, int, int],
        ) -> None:
            bar_left = self.HUD_COLUMN_LEFT + 39
            bar_right = self.HUD_COLUMN_RIGHT - 6
            bar_top = bottom + 18.0
            self.draw_hud_panel(
                self.HUD_COLUMN_LEFT, bottom - 4, self.HUD_COLUMN_RIGHT, bar_top + 4
            )
            p2.draw_rectangle(
                bar_left, bottom, bar_right, bar_top, 40, 42, 40, 255, True
            )
            fill_right = bar_left + (bar_right - bar_left) * min(max(ratio, 0.0), 1.0)
            if fill_right > bar_left:
                p2.draw_rectangle(
                    bar_left,
                    bottom,
                    fill_right,
                    bar_top,
                    *fill_color,
                    255,
                    True,
                )
            p2.draw_rectangle(
                bar_left,
                bottom,
                bar_right,
                bar_top,
                235,
                224,
                194,
                255,
                False,
            )
            icon_x = (self.HUD_COLUMN_LEFT + bar_left) / 2
            self.draw_hud_icon(icon, icon_x, (bottom + bar_top) / 2)

        draw_bar(self.HEART_POTION_ICON, 649, player.hp / player.max_hp, (205, 54, 65))
        draw_bar(self.RUNNER_ICON, 617, player.sp / player.max_sp, (224, 171, 54))

    def _draw_stack(self, ref: SlotRef, rect: Rect, skip: SlotRef | None) -> None:
        canonical = self.model.canonical_ref(ref)
        if skip is not None and canonical == skip:
            return
        stack = self.model.get(canonical)
        if stack is None:
            return
        size = min(rect.width, rect.height) * 0.78
        self.item_images[stack.item_id].draw(rect.cx, rect.cy, size, size)
        if stack.count > 1:
            self.font_small.draw(rect.right - 24, rect.bottom + 12, str(stack.count), (255, 255, 255))
        ratio = stack.durability_ratio
        if ratio is not None:
            bar_left = rect.left + 5
            bar_right = rect.right - 5
            bar_bottom = rect.bottom + 3
            bar_top = bar_bottom + 6
            if ratio > 0.5:
                color = (80, 201, 104)
            elif ratio > 0.25:
                color = (232, 167, 62)
            else:
                color = (218, 67, 72)
            p2.draw_rectangle(
                bar_left - 1,
                bar_bottom - 1,
                bar_right + 1,
                bar_top + 1,
                20,
                23,
                22,
                235,
                True,
            )
            if ratio > 0:
                p2.draw_rectangle(
                    bar_left,
                    bar_bottom,
                    bar_left + (bar_right - bar_left) * ratio,
                    bar_top,
                    *color,
                    255,
                    True,
                )

    def _draw_durability_tooltip(
        self, ref: SlotRef, mouse_x: float, mouse_y: float
    ) -> None:
        stack = self.model.get(ref)
        if stack is None or stack.durability is None:
            return
        maximum = stack.definition.max_durability
        text = f"{stack.definition.label} · 내구도 {stack.durability}/{maximum}"
        width = max(178.0, 16.0 + len(text) * 9.0)
        left = min(max(mouse_x + 14.0, 8.0), WINDOW_WIDTH - width - 8.0)
        bottom = mouse_y + 16.0
        if bottom + 34.0 > WINDOW_HEIGHT:
            bottom = mouse_y - 42.0
        p2.draw_rectangle(
            left,
            bottom,
            left + width,
            bottom + 32.0,
            24,
            27,
            25,
            242,
            True,
        )
        p2.draw_rectangle(
            left,
            bottom,
            left + width,
            bottom + 32.0,
            220,
            203,
            160,
            255,
            False,
        )
        self.font_small.draw(left + 9.0, bottom + 9.0, text, (255, 241, 204))

    def _draw_stone_axe_grip(
        self,
        player: Player,
        draw_x: float,
        draw_y: float,
        display_scale: float,
    ) -> None:
        grip_offsets = {
            "up": (36.0, 87.0),
            "up_right": (39.0, 87.0),
            "right": (42.0, 81.0),
            "down_right": (42.0, 78.0),
            "down": (42.0, 78.0),
            "down_left": (-42.0, 78.0),
            "left": (-42.0, 81.0),
            "up_left": (-39.0, 87.0),
        }
        motion_x, motion_y, _rotation = HELD_STONE_AXE_MOTION[player.state][
            player.frame_index % len(HELD_STONE_AXE_MOTION[player.state])
        ]
        if player.direction in WEST_FACING_DIRECTIONS:
            motion_x = -motion_x
        grip_x, grip_y = grip_offsets[player.direction]
        center_x = draw_x + (grip_x + motion_x) * display_scale
        center_y = draw_y + (grip_y + motion_y) * display_scale
        side = -1.0 if player.direction in WEST_FACING_DIRECTIONS else 1.0
        connector_left = center_x - (18.0 if side > 0 else 0.0) * display_scale
        connector_right = center_x + (0.0 if side > 0 else 18.0) * display_scale
        p2.draw_rectangle(
            connector_left,
            center_y - 4.0 * display_scale,
            connector_right,
            center_y + 4.0 * display_scale,
            59,
            33,
            26,
            255,
            True,
        )
        p2.draw_rectangle(
            center_x - (14.0 if side > 0 else 0.0) * display_scale,
            center_y - 1.0 * display_scale,
            center_x + (0.0 if side > 0 else 14.0) * display_scale,
            center_y + 2.0 * display_scale,
            130,
            67,
            38,
            255,
            True,
        )

        # A stepped 5x5-pixel fist matches the source sprite's rounded hand.
        fist_unit = 3.0 * display_scale
        p2.draw_rectangle(
            center_x - 2.0 * fist_unit,
            center_y - fist_unit,
            center_x + 3.0 * fist_unit,
            center_y + 2.0 * fist_unit,
            59,
            33,
            26,
            255,
            True,
        )
        p2.draw_rectangle(
            center_x - fist_unit,
            center_y - 2.0 * fist_unit,
            center_x + 2.0 * fist_unit,
            center_y + 3.0 * fist_unit,
            59,
            33,
            26,
            255,
            True,
        )
        p2.draw_rectangle(
            center_x - fist_unit,
            center_y - fist_unit,
            center_x + 2.0 * fist_unit,
            center_y + 2.0 * fist_unit,
            238,
            157,
            105,
            255,
            True,
        )
        p2.draw_rectangle(
            center_x - fist_unit,
            center_y - fist_unit,
            center_x + fist_unit,
            center_y,
            255,
            208,
            162,
            255,
            True,
        )
        p2.draw_rectangle(
            center_x,
            center_y + fist_unit,
            center_x + 2.0 * fist_unit,
            center_y + 2.0 * fist_unit,
            139,
            74,
            45,
            255,
            True,
        )

    def draw_equipped_world_tool(
        self,
        player: Player,
        *,
        behind: bool,
        x: float | None = None,
        y: float | None = None,
        display_scale: float = 1.0,
    ) -> None:
        """Draw held items and front/back action arcs."""
        stack = self.model.tool_slot
        if stack is None:
            return

        image = self.held_item_images[stack.item_id]
        draw_x = player.x if x is None else x
        draw_y = player.y if y is None else y
        if player.state in ("idle", "walk", "run"):
            is_stone_axe = stack.item_id == "stone_axe"
            if is_stone_axe and not behind:
                self._draw_stone_axe_grip(
                    player, draw_x, draw_y, display_scale
                )
                return
            # The stone axe shaft is always behind the authored body so the
            # existing hand pixels wrap over it instead of the axe covering
            # the face/torso like a pasted-on icon.
            is_behind = (
                True
                if is_stone_axe
                else player.direction in NORTH_FACING_DIRECTIONS
            )
            if behind != is_behind:
                return
            offsets = {
                "up": (-34.0, 82.0),
                "up_right": (37.0, 84.0),
                "right": (48.0, 80.0),
                "down_right": (43.0, 76.0),
                "down": (38.0, 74.0),
                "down_left": (-43.0, 76.0),
                "left": (-48.0, 80.0),
                "up_left": (-37.0, 84.0),
            }
            if is_stone_axe:
                offsets = {
                    "up": (39.0, 102.0),
                    "up_right": (42.0, 99.0),
                    "right": (45.0, 96.0),
                    "down_right": (45.0, 90.0),
                    "down": (42.0, 87.0),
                    "down_left": (-45.0, 90.0),
                    "left": (-45.0, 96.0),
                    "up_left": (-42.0, 99.0),
                }
            rotations = {
                "up": 0.42 if is_stone_axe else 0.18,
                "up_right": 0.30 if is_stone_axe else 0.10,
                "right": 0.16 if is_stone_axe else 0.0,
                "down_right": 0.0 if is_stone_axe else -0.10,
                "down": -0.11 if is_stone_axe else -0.18,
                "down_left": 0.0 if is_stone_axe else 0.10,
                "left": -0.16 if is_stone_axe else 0.0,
                "up_left": -0.30 if is_stone_axe else -0.10,
            }
            offset_x, offset_y = offsets[player.direction]
            rotation = rotations[player.direction]
            if is_stone_axe:
                motion = HELD_STONE_AXE_MOTION[player.state][
                    player.frame_index % len(HELD_STONE_AXE_MOTION[player.state])
                ]
                motion_x, motion_y, motion_rotation = motion
                if player.direction in WEST_FACING_DIRECTIONS:
                    motion_x = -motion_x
                    motion_rotation = -motion_rotation
                offset_x += motion_x
                offset_y += motion_y
                rotation += motion_rotation
            image.composite_draw(
                rotation,
                "h" if player.direction in WEST_FACING_DIRECTIONS else "",
                draw_x + offset_x * display_scale,
                draw_y + offset_y * display_scale,
                (84 if is_stone_axe else 48) * display_scale,
                (84 if is_stone_axe else 48) * display_scale,
            )
            return

        definition = ITEMS[stack.item_id]
        if (
            player.state not in ("attack", "axe", "mine", "fish")
            or definition.action != player.state
        ):
            return

        phase = min(player.frame_index, 3)
        is_side = player.direction in ("left", "right")
        # On side swings the wind-up passes behind the body, then the tool
        # crosses in front. Front/back retain their established depth order.
        is_behind = (
            player.direction in NORTH_FACING_DIRECTIONS
            or (is_side and phase == 0)
        )
        if behind != is_behind:
            return
        front_paths = {
            "axe": (
                ((34.0, 105.0, 0.72), (22.0, 91.0, 0.25), (-4.0, 65.0, -0.68), (27.0, 87.0, 0.15)),
                62,
            ),
            "mine": (
                ((-31.0, 105.0, -0.58), (-17.0, 90.0, -0.18), (8.0, 60.0, 0.62), (-22.0, 85.0, -0.08)),
                62,
            ),
            "fish": (
                ((28.0, 100.0, -0.34), (38.0, 89.0, 0.02), (45.0, 78.0, 0.38), (32.0, 92.0, 0.04)),
                68,
            ),
            "attack": (
                ((39.0, 101.0, 0.72), (24.0, 88.0, 0.24), (-8.0, 62.0, -0.70), (29.0, 86.0, 0.12)),
                66,
            ),
        }
        back_paths = {
            "axe": (
                ((-43.0, 105.0, -0.72), (-35.0, 91.0, -0.25), (39.0, 65.0, 0.68), (-34.0, 87.0, -0.15)),
                62,
            ),
            "mine": (
                ((43.0, 105.0, 0.58), (35.0, 90.0, 0.18), (-39.0, 60.0, -0.62), (35.0, 85.0, 0.08)),
                62,
            ),
            "fish": (
                ((-35.0, 100.0, 0.34), (-42.0, 89.0, -0.02), (-47.0, 78.0, -0.38), (-36.0, 92.0, -0.04)),
                68,
            ),
            "attack": (
                ((-45.0, 101.0, -0.72), (-34.0, 88.0, -0.24), (42.0, 62.0, 0.70), (-35.0, 86.0, -0.12)),
                66,
            ),
        }
        if is_side:
            path, size = CUSTOM_SIDE_TOOL_PATHS[player.state]
        else:
            path, size = (back_paths if is_behind else front_paths)[player.state]
        offset_x, offset_y, rotation = path[phase]
        flip = "h" if player.direction in WEST_FACING_DIRECTIONS else ""
        if player.direction in WEST_FACING_DIRECTIONS:
            offset_x = -offset_x
            rotation = -rotation
        image.composite_draw(
            rotation,
            flip,
            draw_x + offset_x * display_scale,
            draw_y + offset_y * display_scale,
            size * display_scale,
            size * display_scale,
        )

