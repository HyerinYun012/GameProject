"""Inventory and equipment data model for the The Last Wile Human prototype.

The module intentionally has no Pico2D dependency, so the game state can be
unit-tested without opening a window.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal


ItemCategory = Literal["tool", "armor", "material", "utility"]
SlotArea = Literal["inventory", "hotbar", "tool", "armor"]

INVENTORY_SIZE = 15
HOTBAR_SIZE = 5


@dataclass(frozen=True, slots=True)
class ItemDefinition:
    item_id: str
    label: str
    icon_filename: str
    category: ItemCategory
    max_stack: int = 1
    defense: int = 0
    action: str | None = None
    max_durability: int | None = None
    heal_amount: int = 0


@dataclass(frozen=True, slots=True)
class CraftingRecipe:
    output_item_id: str
    ingredients: tuple[tuple[str, int], ...]

    @property
    def output(self) -> ItemDefinition:
        return ITEMS[self.output_item_id]


ITEMS: dict[str, ItemDefinition] = {
    "wooden_sword": ItemDefinition(
        "wooden_sword", "나무 검", "wooden sword.png", "tool",
        action="attack", max_durability=40,
    ),
    "stone_sword": ItemDefinition(
        "stone_sword", "돌 검", "Stone Sword.png", "tool",
        action="attack", max_durability=80,
    ),
    "fishing_rod": ItemDefinition(
        "fishing_rod", "낚싯대", "fishing rod.png", "tool",
        action="fish", max_durability=30,
    ),
    "torch": ItemDefinition("torch", "횃불", "torchlight.png", "tool", action="torch"),
    "wooden_pickaxe": ItemDefinition(
        "wooden_pickaxe", "나무 곡괭이", "Wooden Pickaxe.png", "tool",
        action="mine", max_durability=24,
    ),
    "stone_pickaxe": ItemDefinition(
        "stone_pickaxe", "돌 곡괭이", "stone pickaxe.png", "tool",
        action="mine", max_durability=60,
    ),
    "wooden_axe": ItemDefinition(
        "wooden_axe", "나무 도끼", "wooden ax.png", "tool",
        action="axe", max_durability=24,
    ),
    "stone_axe": ItemDefinition(
        "stone_axe", "돌 도끼", "stone ax.png", "tool",
        action="axe", max_durability=60,
    ),
    "wooden_spear": ItemDefinition(
        "wooden_spear", "나무 창", "Wooden Spear.png", "tool",
        action="attack", max_durability=12,
    ),
    "stone_spear": ItemDefinition(
        "stone_spear", "돌 창", "Stone Spear.png", "tool",
        action="attack", max_durability=21,
    ),
    "light_armor": ItemDefinition(
        "light_armor", "간이 갑옷", "Light armor.png", "armor",
        max_durability=20,
    ),
    "wood": ItemDefinition("wood", "나뭇가지", "wood.png", "material", max_stack=10),
    "stone": ItemDefinition("stone", "돌", "stone.png", "material", max_stack=10),
    "fiber": ItemDefinition("fiber", "섬유", "fiber.png", "material", max_stack=10),
    "fruit": ItemDefinition(
        "fruit", "사과", "apple.png", "material", max_stack=10,
        heal_amount=5,
    ),
    "fish": ItemDefinition(
        "fish", "생선", "fish.png", "material", max_stack=10,
        heal_amount=5,
    ),
    "cooked_fish": ItemDefinition(
        "cooked_fish", "익힌 생선", "cooked_fish.png", "material", max_stack=10,
        heal_amount=10,
    ),
    "travel_bedding": ItemDefinition("travel_bedding", "간이 침구", "travel bedding set.png", "utility"),
    "campfire": ItemDefinition("campfire", "모닥불", "bonfire.png", "utility"),
}

CRAFTING_RECIPES: tuple[CraftingRecipe, ...] = (
    CraftingRecipe("stone_axe", (("wood", 2), ("stone", 2), ("fiber", 1))),
    CraftingRecipe("stone_pickaxe", (("wood", 1), ("stone", 2), ("fiber", 1))),
    CraftingRecipe("wooden_spear", (("wood", 2), ("fiber", 1))),
    CraftingRecipe("light_armor", (("wood", 2), ("fiber", 3))),
    CraftingRecipe("torch", (("wood", 1), ("fiber", 1))),
    CraftingRecipe("campfire", (("wood", 2), ("stone", 3))),
    CraftingRecipe("travel_bedding", (("fiber", 4), ("wood", 1))),
    CraftingRecipe("wooden_sword", (("wood", 2), ("fiber", 1))),
    CraftingRecipe("stone_sword", (("wood", 1), ("stone", 2), ("fiber", 1))),
    CraftingRecipe("stone_spear", (("wood", 2), ("stone", 2), ("fiber", 1))),
    CraftingRecipe("fishing_rod", (("wood", 2), ("fiber", 2))),
    CraftingRecipe("wooden_axe", (("wood", 1), ("fiber", 1))),
    CraftingRecipe("wooden_pickaxe", (("wood", 2), ("fiber", 1))),
)

TOOL_ITEM_IDS = frozenset(item_id for item_id, item in ITEMS.items() if item.category == "tool")
ARMOR_ITEM_IDS = frozenset(item_id for item_id, item in ITEMS.items() if item.category == "armor")


@dataclass(slots=True)
class ItemStack:
    item_id: str
    count: int = 1
    durability: int | None = None

    def __post_init__(self) -> None:
        if self.item_id not in ITEMS:
            raise KeyError(f"Unknown item: {self.item_id}")
        if self.count <= 0:
            raise ValueError("Item stack count must be positive")
        if self.count > ITEMS[self.item_id].max_stack:
            raise ValueError("Item stack exceeds its maximum size")
        maximum = ITEMS[self.item_id].max_durability
        if maximum is None:
            if self.durability is not None:
                raise ValueError("Non-durable items cannot have durability")
        elif self.durability is None:
            self.durability = maximum
        elif not 0 <= self.durability <= maximum:
            raise ValueError("Item durability is outside its valid range")

    @property
    def definition(self) -> ItemDefinition:
        return ITEMS[self.item_id]

    @property
    def durability_ratio(self) -> float | None:
        maximum = self.definition.max_durability
        if maximum is None or self.durability is None:
            return None
        return self.durability / maximum

    def lose_durability(self, amount: int) -> bool:
        if amount < 0:
            raise ValueError("Durability loss cannot be negative")
        if self.definition.max_durability is None or self.durability is None:
            return False
        self.durability = max(0, self.durability - amount)
        return self.durability == 0


@dataclass(frozen=True, slots=True)
class SlotRef:
    area: SlotArea
    index: int | None = None

    @classmethod
    def inventory(cls, index: int) -> "SlotRef":
        return cls("inventory", index)

    @classmethod
    def hotbar(cls, index: int) -> "SlotRef":
        return cls("hotbar", index)

    @classmethod
    def tool(cls) -> "SlotRef":
        return cls("tool")

    @classmethod
    def armor(cls) -> "SlotRef":
        return cls("armor")


STARTING_TOOL_LOADOUT: tuple[tuple[str, int], ...] = (
    ("wooden_axe", 1),
    ("wooden_pickaxe", 1),
    ("fishing_rod", 1),
    ("wooden_sword", 1),
    ("torch", 1),
    ("stone_axe", 1),
    ("stone_pickaxe", 1),
    ("stone_sword", 1),
    ("wooden_spear", 1),
    ("stone_spear", 1),
)

# Backwards-compatible public name used by older prototype code and tests.
DEMO_LOADOUT = STARTING_TOOL_LOADOUT


class InventoryModel:
    """Single-source-of-truth storage for inventory, hotbar, and equipment."""

    def __init__(self, *, base_defense: int = 0) -> None:
        self.slots: list[ItemStack | None] = [None] * INVENTORY_SIZE
        self.tool_slot: ItemStack | None = None
        self.armor_slot: ItemStack | None = None
        self.base_defense = base_defense

    @classmethod
    def demo(cls) -> "InventoryModel":
        model = cls()
        model.seed_demo_inventory()
        return model

    @property
    def hotbar(self) -> tuple[ItemStack | None, ...]:
        """A live view of inventory slots 0..4, never separate storage."""
        return tuple(self.slots[:HOTBAR_SIZE])

    @property
    def defense(self) -> int:
        bonus = self.armor_slot.definition.defense if self.armor_slot else 0
        return self.base_defense + bonus

    @property
    def equipped_tool_definition(self) -> ItemDefinition | None:
        return self.tool_slot.definition if self.tool_slot else None

    def seed_demo_inventory(self) -> None:
        """Start with tools only and leave the remaining inventory slots empty."""
        if len(STARTING_TOOL_LOADOUT) > INVENTORY_SIZE:
            raise RuntimeError("Starting tool loadout does not fit in the inventory")
        self.slots = [ItemStack(item_id, count) for item_id, count in STARTING_TOOL_LOADOUT]
        self.slots.extend([None] * (INVENTORY_SIZE - len(self.slots)))
        self.tool_slot = None
        self.armor_slot = None

    def canonical_ref(self, ref: SlotRef) -> SlotRef:
        if ref.area == "hotbar":
            if ref.index is None or not 0 <= ref.index < HOTBAR_SIZE:
                raise IndexError("Hotbar index out of range")
            return SlotRef.inventory(ref.index)
        if ref.area == "inventory":
            if ref.index is None or not 0 <= ref.index < INVENTORY_SIZE:
                raise IndexError("Inventory index out of range")
            return ref
        if ref.area in ("tool", "armor"):
            if ref.index is not None:
                raise ValueError("Equipment slots do not use an index")
            return ref
        raise ValueError(f"Unknown slot area: {ref.area}")

    def get(self, ref: SlotRef) -> ItemStack | None:
        ref = self.canonical_ref(ref)
        if ref.area == "inventory":
            assert ref.index is not None
            return self.slots[ref.index]
        return self.tool_slot if ref.area == "tool" else self.armor_slot

    def _set(self, ref: SlotRef, stack: ItemStack | None) -> None:
        ref = self.canonical_ref(ref)
        if ref.area == "inventory":
            assert ref.index is not None
            self.slots[ref.index] = stack
        elif ref.area == "tool":
            self.tool_slot = stack
        else:
            self.armor_slot = stack

    def slot_accepts(self, ref: SlotRef, stack: ItemStack | None) -> bool:
        if stack is None:
            return True
        ref = self.canonical_ref(ref)
        if ref.area == "inventory":
            return True
        if ref.area == "tool":
            return True
        return stack.definition.category == "armor"

    def add_item(self, item_id: str, count: int = 1) -> int:
        """Collect an item automatically; return the quantity that did not fit."""
        if item_id not in ITEMS:
            raise KeyError(f"Unknown item: {item_id}")
        if count < 0:
            raise ValueError("Cannot add a negative item count")
        if count == 0:
            return 0

        definition = ITEMS[item_id]
        remaining = count
        for stack in self.slots:
            if stack is None or stack.item_id != item_id:
                continue
            moved = min(definition.max_stack - stack.count, remaining)
            stack.count += moved
            remaining -= moved
            if remaining == 0:
                return 0

        for index, stack in enumerate(self.slots):
            if stack is not None:
                continue
            moved = min(definition.max_stack, remaining)
            self.slots[index] = ItemStack(item_id, moved)
            remaining -= moved
            if remaining == 0:
                return 0
        return remaining

    def add_stack(self, stack: ItemStack) -> int:
        """Add an existing stack while preserving per-instance durability."""
        if stack.definition.max_durability is None:
            return self.add_item(stack.item_id, stack.count)
        for index, current in enumerate(self.slots):
            if current is None:
                self.slots[index] = ItemStack(
                    stack.item_id, stack.count, stack.durability
                )
                return 0
        return stack.count

    def take(self, source: SlotRef, count: int | None = None) -> ItemStack | None:
        """Remove and return a stack (or part of it) from a slot.

        World dropping uses this operation so an item is only removed from the
        inventory after a visible world item has been created.
        """
        source = self.canonical_ref(source)
        stack = self.get(source)
        if stack is None:
            return None
        if count is not None and count <= 0:
            raise ValueError("Take count must be positive")
        if count is None or count >= stack.count:
            self._set(source, None)
            return stack
        stack.count -= count
        return ItemStack(stack.item_id, count, stack.durability)

    def remove_item(self, item_id: str, count: int = 1) -> int:
        """Remove up to ``count`` items and return the amount actually removed."""
        if item_id not in ITEMS:
            raise KeyError(f"Unknown item: {item_id}")
        if count < 0:
            raise ValueError("Cannot remove a negative item count")
        remaining = count
        for index, stack in enumerate(self.slots):
            if remaining == 0:
                break
            if stack is None or stack.item_id != item_id:
                continue
            removed = min(stack.count, remaining)
            stack.count -= removed
            remaining -= removed
            if stack.count == 0:
                self.slots[index] = None
        return count - remaining

    def item_count(self, item_id: str) -> int:
        if item_id not in ITEMS:
            raise KeyError(f"Unknown item: {item_id}")
        return sum(
            stack.count
            for stack in self.slots
            if stack is not None and stack.item_id == item_id
        )

    def has_recipe_ingredients(self, recipe: CraftingRecipe) -> bool:
        return all(
            self.item_count(item_id) >= needed
            for item_id, needed in recipe.ingredients
        )

    def craft(self, recipe: CraftingRecipe) -> bool:
        """Atomically consume materials and add one crafted item."""
        if not self.has_recipe_ingredients(recipe):
            return False
        snapshot = [
            None
            if stack is None
            else ItemStack(stack.item_id, stack.count, stack.durability)
            for stack in self.slots
        ]
        for item_id, needed in recipe.ingredients:
            if self.remove_item(item_id, needed) != needed:
                self.slots = snapshot
                return False
        if self.add_item(recipe.output_item_id, 1) != 0:
            self.slots = snapshot
            return False
        return True

    def try_move(self, source: SlotRef, target: SlotRef) -> bool:
        """Move, merge, or swap two slots without ever losing an item."""
        source = self.canonical_ref(source)
        target = self.canonical_ref(target)
        source_stack = self.get(source)
        if source_stack is None:
            return False
        if source == target:
            return True

        target_stack = self.get(target)
        if not self.slot_accepts(target, source_stack):
            return False

        if target_stack and target_stack.item_id == source_stack.item_id:
            room = source_stack.definition.max_stack - target_stack.count
            if room <= 0:
                return False
            moved = min(room, source_stack.count)
            target_stack.count += moved
            source_stack.count -= moved
            if source_stack.count == 0:
                self._set(source, None)
            return True

        if target_stack is not None and not self.slot_accepts(source, target_stack):
            return False
        self._set(source, target_stack)
        self._set(target, source_stack)
        return True


__all__ = [
    "ARMOR_ITEM_IDS", "CRAFTING_RECIPES", "DEMO_LOADOUT", "HOTBAR_SIZE",
    "INVENTORY_SIZE", "ITEMS", "STARTING_TOOL_LOADOUT", "TOOL_ITEM_IDS",
    "CraftingRecipe", "InventoryModel", "ItemDefinition", "ItemStack", "SlotRef",
]
