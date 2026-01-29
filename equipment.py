HAND_SLOTS = {
    "left_hand": "🖐 Левая рука",
    "right_hand": "🖐 Правая рука"
}

ARMOR_SLOTS = {
    "armor": "🛡 Броня",
    "helmet": "🪖 Шлем"
}

ACCESSORY_SLOTS = {
    "accessory_1": "💍 Аксессуар 1",
    "accessory_2": "💍 Аксессуар 2"
}



def equip_item(character, item_index: int):
    if item_index < 0 or item_index >= len(character.inventory):
        return False, "❌ Неверный номер предмета."

    item = character.inventory[item_index]

    if item.slot == "Оружие":
        for slot in HAND_SLOTS:
            if character.equipment[slot] is None:
                character.equipment[slot] = item
                character.inventory.pop(item_index)
                return True, f"🗡 {item.name} экипирован в {slot.replace('_', ' ')}."
        return False, "❌ Обе руки заняты."

    if item.slot == "Броня":
        character.equipment["armor"] = item
    elif item.slot == "Шлем":
        character.equipment["helmet"] = item
    elif item.slot == "Аксессуар":
        for slot in ACCESSORY_SLOTS:
            if character.equipment[slot] is None:
                character.equipment[slot] = item
                character.inventory.pop(item_index)
                return True, f"💍 {item.name} экипирован."
        return False, "❌ Все слоты аксессуаров заняты."
    else:
        return False, "❌ Этот предмет нельзя экипировать."

    character.inventory.pop(item_index)
    return True, f"✅ {item.name} экипирован."
