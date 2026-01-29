# enemies.py

FIRST_ENEMY_ID = "cave_rat"

ENEMIES = {
    "cave_rat": {
        "id": "cave_rat",
        "name": "🪲 Пещерная крыса",
        "description": "Мелкая, но наглая тварь. Идеальная цель для первого боя.",
        "guaranteed_win": True,
        "rewards": {
            "materials": {
                "Крысиный хвост": 1
            },
            "unlock_recipes": True
        }
    }
}
