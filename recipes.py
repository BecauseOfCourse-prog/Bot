from models import Item

RECIPES = {
    "rat_dagger": {
        "name": "🗡 Крысиный кинжал",
        "requires": {
            "Крысиный хвост": 2
        },
        "result": Item(
            name="Крысиный кинжал",
            slot="Оружие",
            description="Грубо сделанный кинжал. Лучше палки."
        )
    }
}
