import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from config import BOT_TOKEN
from models import Item, Character
from enemies import ENEMIES, FIRST_ENEMY_ID
from battles import fight_enemy
from recipes import RECIPES
import storage
from equipment import equip_item
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from locations import LOCATIONS
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext


bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

RACES = {
    "Человек": "Универсальный и выносливый.",
    "Эльф": "Ловкий и зоркий.",
    "Дворф": "Крепкий и упорный."
}


class EquipFSM(StatesGroup):
    choosing_slot = State()

class BattleFSM(StatesGroup):
    choosing_location = State()


def main_menu():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="⚔️ Бой")],
            [KeyboardButton(text="🛠 Крафт")],
            [KeyboardButton(text="🎒 Инвентарь"), KeyboardButton(text="👤 Профиль")],
            [KeyboardButton(text="🗑 Удалить персонажа")]
        ],
        resize_keyboard=True
    )




@dp.message(Command("start"))
async def start(message: types.Message):
    if storage.player_exists(message.from_user.id):
        await message.answer(
            "Ты уже создал персонажа.",
            reply_markup=main_menu()
        )
        return

    keyboard = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=race)] for race in RACES],
        resize_keyboard=True
    )

    await message.answer(
        "Добро пожаловать в мир фэнтези!\n\n"
        "Выбери расу персонажа:",
        reply_markup=keyboard
    )


@dp.message(lambda m: m.text == "⚔️ Бой")
async def choose_location(message: types.Message, state: FSMContext):
    c = storage.load_player(message.from_user.id)

    available = [
        loc for loc in LOCATIONS.values()
        if c.level >= loc["min_level"]
    ]

    if not available:
        await message.answer("❌ Нет доступных локаций.")
        return

    kb = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=loc["name"])] for loc in available],
        resize_keyboard=True
    )

    await state.set_state(BattleFSM.choosing_location)
    await message.answer("📍 Выбери локацию:", reply_markup=kb)


@dp.message(BattleFSM.choosing_location)
async def start_battle(message: types.Message, state: FSMContext):
    location = next(
        (l for l in LOCATIONS.values() if l["name"] == message.text),
        None
    )

    if not location:
        await message.answer("❌ Выбери локацию кнопкой.")
        return

    await state.clear()

    # Пока — всегда первый враг
    from battles import fight_enemy
    await fight_enemy(message, location["enemies"][0])


@dp.message(lambda m: m.text == "🛠 Крафт")
async def craft(message: types.Message):
    c = storage.load_player(message.from_user.id)

    if not c.recipes_unlocked:
        await message.answer("📜 У тебя пока нет доступных рецептов.")
        return

    recipe = RECIPES["rat_dagger"]

    text = f"🛠 Рецепт: {recipe['name']}\n\nТребуется:\n"
    for mat, amt in recipe["requires"].items():
        have = c.materials.get(mat, 0)
        text += f"- {mat}: {have}/{amt}\n"

    await message.answer(text + "\nНапиши `Скрафтить` чтобы создать предмет.")


@dp.message(lambda m: m.text.lower() == "скрафтить")
async def do_craft(message: types.Message):
    c = storage.load_player(message.from_user.id)
    recipe = RECIPES["rat_dagger"]

    for mat, amt in recipe["requires"].items():
        if c.materials.get(mat, 0) < amt:
            await message.answer("❌ Недостаточно материалов.")
            return

    for mat, amt in recipe["requires"].items():
        c.materials[mat] -= amt

    c.inventory.append(recipe["result"])
    storage.save_player(message.from_user.id, c)

    await message.answer("✅ Ты создал 🗡 Крысиный кинжал!")


@dp.message(lambda m: m.text in RACES)
async def create_character(message: types.Message):
    user_id = message.from_user.id

    if storage.player_exists(user_id):
        await message.answer("У тебя уже есть персонаж.")
        return

    starter_items = [
        Item("Палка", "Оружие", "Обычная деревянная палка. Лучше, чем ничего."),
        Item("Рубаха", "Броня", "Простая тканевая рубаха.")
    ]

    character = Character(
        name=message.from_user.first_name,
        race=message.text,
        inventory=starter_items
    )

    storage.save_player(user_id, character)

    await message.answer(
        f"🧙 Персонаж создан!\n\n"
        f"Имя: {character.name}\n"
        f"Раса: {character.race}\n"
        f"{RACES[character.race]}",
        reply_markup=main_menu()
    )


@dp.message(lambda m: m.text == "🎒 Инвентарь")
async def inventory(message: types.Message):
    c = storage.load_player(message.from_user.id)

    slot_names = {
        "left_hand": "🖐 Левая рука",
        "right_hand": "🖐 Правая рука",
        "armor": "🛡 Броня",
        "helmet": "🪖 Шлем",
        "accessory_1": "💍 Аксессуар 1",
        "accessory_2": "💍 Аксессуар 2"
    }

    text = "🎒 Инвентарь:\n\n"

    # экипированные
    for slot, item in c.equipment.items():
        if item:
            text += f"• {item.name} — {slot_names[slot]}\n"

    # не экипированные
    for item in c.inventory:
        text += f"• {item.name}\n"

    text += "\nЧтобы экипировать предмет:\n`Экипировать <название>`"

    await message.answer(text)


@dp.message(lambda m: m.text.lower().startswith("экипировать"))
async def equip_start(message: types.Message, state: FSMContext):
    item_name = message.text.replace("Экипировать", "").strip()

    c = storage.load_player(message.from_user.id)
    item = next((i for i in c.inventory if i.name.lower() == item_name.lower()), None)

    if not item:
        await message.answer("❌ Предмет не найден в инвентаре.")
        return

    await state.update_data(item_name=item.name)

    if item.slot == "Оружие":
        buttons = ["🖐 Левая рука", "🖐 Правая рука"]
    elif item.slot == "Броня":
        buttons = ["🛡 Броня"]
    elif item.slot == "Шлем":
        buttons = ["🪖 Шлем"]
    elif item.slot == "Аксессуар":
        buttons = ["💍 Аксессуар 1", "💍 Аксессуар 2"]
    else:
        await message.answer("❌ Этот предмет нельзя экипировать.")
        return

    kb = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=b)] for b in buttons],
        resize_keyboard=True
    )

    await state.set_state(EquipFSM.choosing_slot)
    await message.answer(f"Куда экипировать {item.name}?", reply_markup=kb)


@dp.message(EquipFSM.choosing_slot)
async def equip_finish(message: types.Message, state: FSMContext):
    slot_map = {
        "🖐 Левая рука": "left_hand",
        "🖐 Правая рука": "right_hand",
        "🛡 Броня": "armor",
        "🪖 Шлем": "helmet",
        "💍 Аксессуар 1": "accessory_1",
        "💍 Аксессуар 2": "accessory_2"
    }

    if message.text not in slot_map:
        await message.answer("❌ Выбери слот кнопкой.")
        return

    data = await state.get_data()
    item_name = data["item_name"]

    c = storage.load_player(message.from_user.id)
    item = next(i for i in c.inventory if i.name == item_name)
    slot = slot_map[message.text]

    # если в слоте что-то было — вернуть в инвентарь
    if c.equipment[slot]:
        c.inventory.append(c.equipment[slot])

    c.equipment[slot] = item
    c.inventory.remove(item)

    storage.save_player(message.from_user.id, c)
    await state.clear()

    await message.answer(
        f"✅ {item.name} экипирован в {message.text}",
        reply_markup=main_menu()
    )


@dp.message(lambda m: m.text == "👤 Профиль")
async def profile(message: types.Message):
    c = storage.load_player(message.from_user.id)

    slot_names = {
        "left_hand": "🖐 Левая рука",
        "right_hand": "🖐 Правая рука",
        "armor": "🛡 Броня",
        "helmet": "🪖 Шлем",
        "accessory_1": "💍 Аксессуар 1",
        "accessory_2": "💍 Аксессуар 2"
    }

    text = (
        f"👤 Персонаж\n"
        f"Раса: {c.race}\n"
        f"Уровень: {c.level}\n\n"
        f"🧥 Экипировка:\n"
    )

    for slot, title in slot_names.items():
        item = c.equipment.get(slot)
        text += f"{title}: {item.name if item else '—'}\n"

    await message.answer(text)


@dp.message(lambda m: m.text == "🗑 Удалить персонажа")
async def delete_character(message: types.Message):
    storage.delete_player(message.from_user.id)
    await message.answer(
        "❌ Персонаж удалён.\n\nСоздай нового через /start",
        reply_markup=types.ReplyKeyboardRemove()
    )


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
