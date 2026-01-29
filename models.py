from dataclasses import dataclass, asdict, field
from typing import List, Dict, Optional
from datetime import date

DEFAULT_EQUIPMENT = {
    "right_hand": None,
    "left_hand": None,
    "armor": None,
    "helmet": None,
    "accessory1": None,
    "accessory2": None
}

@dataclass
class Item:
    name: str
    slot: str          # Оружие, Броня, Шлем, Аксессуар
    description: str


@dataclass
class Character:
    name: str
    race: str
    inventory: List[Item]
    level: int = 1

    materials: Dict[str, int] = field(default_factory=dict)

    equipment: Dict[str, Optional[Item]] = field(default_factory=lambda: DEFAULT_EQUIPMENT.copy())

    recipes_unlocked: bool = False
    first_enemy_defeated: bool = False

    daily_battles_left: int = 3
    last_battle_date: str = field(default_factory=lambda: date.today().isoformat())

    def reset_daily_battles_if_needed(self):
        today = date.today().isoformat()
        if self.last_battle_date != today:
            self.daily_battles = 0
            self.last_battle_date = today

    def to_dict(self):
        return {
            "name": self.name,
            "race": self.race,
            "inventory": [asdict(i) for i in self.inventory],
            "materials": self.materials,
            "equipment": {k: asdict(v) if v else None for k, v in self.equipment.items()},
            "recipes_unlocked": self.recipes_unlocked,
            "first_enemy_defeated": self.first_enemy_defeated,
            "daily_battles_left": self.daily_battles_left,
            "last_battle_date": self.last_battle_date,
            "level": self.level
        }

    @staticmethod
    def from_dict(data: dict):
        c = Character(
            name=data["name"],
            race=data["race"],
            inventory=[Item(**i) for i in data.get("inventory", [])],
            materials=data.get("materials", {}),
            recipes_unlocked=data.get("recipes_unlocked", False),
            first_enemy_defeated=data.get("first_enemy_defeated", False),
            daily_battles_left=data.get("daily_battles_left", 3),
            last_battle_date=data.get("last_battle_date", date.today().isoformat()),
            level=data.get("level", 1)
        )

        # Загружаем предметы
        equipment_data = data.get("equipment", {})
        for slot in DEFAULT_EQUIPMENT:
            item = equipment_data.get(slot)
            c.equipment[slot] = Item(**item) if item else None

        return c



