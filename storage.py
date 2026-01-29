# storage.py

import json
import os
from models import Character

DATA_DIR = "data/players"


def get_player_path(user_id: int) -> str:
    return f"{DATA_DIR}/{user_id}.json"


def player_exists(user_id: int) -> bool:
    return os.path.exists(get_player_path(user_id))


def load_player(user_id: int) -> Character:
    path = get_player_path(user_id)

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    # 🔁 миграции полей персонажа
    if "daily_battles" in data:
        data["daily_battles_left"] = data.pop("daily_battles")

    if "daily_battles_left" not in data:
        data["daily_battles_left"] = 3

    if "level" not in data:
        data["level"] = 1

    # 🔁 восстановление предметов
    from models import Item

    data["inventory"] = [
        Item(**item) if isinstance(item, dict) else item
        for item in data.get("inventory", [])
    ]

    data["equipment"] = {
        slot: Item(**item) if isinstance(item, dict) else item
        for slot, item in data.get("equipment", {}).items()
        if item
    }

    character = Character(**data)
    return character


def save_player(user_id: int, character: Character):
    os.makedirs(DATA_DIR, exist_ok=True)

    # конвертируем Item → dict
    data_to_save = character.__dict__.copy()

    data_to_save["inventory"] = [
        item.__dict__ if hasattr(item, "__dict__") else item
        for item in character.inventory
    ]

    data_to_save["equipment"] = {
        slot: item.__dict__ if item and hasattr(item, "__dict__") else item
        for slot, item in character.equipment.items()
    }

    with open(get_player_path(user_id), "w", encoding="utf-8") as f:
        json.dump(data_to_save, f, ensure_ascii=False, indent=2)


