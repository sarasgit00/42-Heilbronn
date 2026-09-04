from typing import Callable, List


# combines 2 spells and gives them back
def spell_combiner(spell1: Callable, spell2: Callable) -> Callable:
    return lambda target, power: (spell1(target, power), spell2(target, power))


# verstaerkt power of a spell
def power_amplifier(base_spell: Callable, multiplier: int) -> Callable:
    return lambda target, power: base_spell(target, power * multiplier)


# casts spell only if condiion is satisfied
def conditional_caster(condition: Callable, spell: Callable) -> Callable:
    return lambda target, power: (
        spell(target, power) if condition(target, power) else "Spell fizzled"
    )


# spells one after one
def spell_sequence(spells: List[Callable]) -> Callable:
    return lambda target, power: [spell(target, power) for spell in spells]


# extra functions
def fireball_func(target: str, power: int) -> str:
    return f"Fireball hits {target} for {power} damage"


def heal_func(target: str, power: int) -> str:
    return f"Heals {target}"


def main() -> None:
    print("Testing spell combiner...")
    target = "Dragon"
    power = 10
    combined = spell_combiner(fireball_func, heal_func)
    result = combined(target, power)
    print(f"Combined spell result: {result[0]}, {result[1]}")
    print()
    print("Testing power amplifier...")
    power_amplifier(fireball_func, 3)
    print(f"Original: {power}, Amplified: {power * 3}")


if __name__ == "__main__":
    main()
