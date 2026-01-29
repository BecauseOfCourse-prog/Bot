from enemies import ENEMIES, FIRST_ENEMY_ID
import storage

MAX_DAILY_BATTLES = 3


async def fight_enemy(message, enemy_id: str):
    user_id = message.from_user.id
    character = storage.load_player(user_id)

    enemy = ENEMIES.get(enemy_id)
    if not enemy:
        await message.answer("❌ Противник не найден.")
        return

    # Проверка лимита боёв
    if character.daily_battles_left <= 0:
        await message.answer("❌ Сегодня ты больше не можешь сражаться.")
        return

    await message.answer(
        f"⚔️ Бой начинается!\n\n"
        f"{enemy['name']}\n"
        f"{enemy['description']}"
    )

    # 🔰 Обучающий бой — всегда победа
    victory = enemy.get("guaranteed_win", False)

    if victory:
        character.daily_battles_left -= 1

        loot_text = ""

        # Материалы
        for mat, amount in enemy["rewards"].get("materials", {}).items():
            character.materials[mat] = character.materials.get(mat, 0) + amount
            loot_text += f"+{amount} {mat}\n"

        # Рецепты
        if enemy["rewards"].get("unlock_recipes"):
            character.recipes_unlocked = True

        storage.save_player(user_id, character)

        await message.answer(
            "🏆 Победа!\n\n"
            f"🎁 Добыча:\n{loot_text}\n"
            "📜 Открыты первые рецепты!"
        )
    else:
        await message.answer("❌ Ты проиграл.")
