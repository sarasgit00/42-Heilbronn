from ex0 import AquaFactory, FlameFactory, CreatureFactory
from ex1 import HealingCreatureFactory, TransformCreatureFactory
from ex2 import (
    BattleStrategy,
    NormalStrategy,
    DefensiveStrategy,
    AggressiveStrategy,
    InvalidStrategyCreatureError,
)


Opponent = tuple[CreatureFactory, BattleStrategy]


def run_fight(left: Opponent, right: Opponent) -> None:
    left_creature = left[0].create_base()
    right_creature = right[0].create_base()
    left_strategy = left[1]
    right_strategy = right[1]

    print("* Battle *")
    print(left_creature.describe())
    print("vs.")
    print(right_creature.describe())
    print("now fight!")

    for message in left_strategy.act(left_creature):
        print(message)
    for message in right_strategy.act(right_creature):
        print(message)


def run_tournament(opponents: list[Opponent]) -> None:
    print("*** Tournament ***")
    print(f"{len(opponents)} opponents involved")
    for i in range(len(opponents)):
        for j in range(i + 1, len(opponents)):
            run_fight(opponents[i], opponents[j])


if __name__ == "__main__":
    flame_factory = FlameFactory()
    aqua_factory = AquaFactory()
    healing_factory = HealingCreatureFactory()
    transform_factory = TransformCreatureFactory()

    normal = NormalStrategy()
    defensive = DefensiveStrategy()
    aggressive = AggressiveStrategy()

    print("Tournament 0 (basic)")
    print("[ (Flameling+Normal), (Healing+Defensive) ]")
    try:
        run_tournament([(flame_factory, normal), (healing_factory, defensive)])
    except InvalidStrategyCreatureError as exc:
        print(f"Battle error, aborting tournament: {exc}")
    print()

    print("Tournament 1 (error)")
    print("[ (Flameling+Aggressive), (Healing+Defensive) ]")
    try:
        run_tournament(
            [(flame_factory, aggressive), (healing_factory, defensive)]
        )
    except InvalidStrategyCreatureError as exc:
        print(f"Battle error, aborting tournament: {exc}")
    print()

    print("Tournament 2 (multiple)")
    print("[ (Aquabub+Normal), (Healing+Defensive), (Transform+Aggressive) ]")
    try:
        run_tournament(
            [
                (aqua_factory, normal),
                (healing_factory, defensive),
                (transform_factory, aggressive),
            ]
        )
    except InvalidStrategyCreatureError as exc:
        print(f"Battle error, aborting tournament: {exc}")
