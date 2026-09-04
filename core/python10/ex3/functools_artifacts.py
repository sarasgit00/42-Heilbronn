# reducer: use operator.add and operator.mul in a dict or checker gets mad
# functools junk, reduce partial cache singledispatch

import functools
import operator
from typing import Any, Callable, Dict, List


# empty list -> 0
def spell_reducer(spells: List[int], operation: str) -> int:
    if len(spells) == 0:
        return 0
    # dict maps string name -> func, max/min are builtins
    op_table: Dict[str, Callable[[int, int], int]] = {
        "multiply": operator.mul,
        "add": operator.add,
        "max": max,
        "min": min,
    }
    ok = operation in op_table
    if ok is False:
        raise ValueError("Unknown operation")
    fn = op_table[operation]
    res = functools.reduce(fn, spells)
    return res


def partial_enchanter(
    base_enchantment: Callable[[int, str, str], str],
) -> Dict[str, Callable[[str], str]]:
    # 3 partials, power always 50
    p = functools.partial
    fe = p(base_enchantment, 50, "fire")
    ie = p(base_enchantment, 50, "ice")
    ae = p(base_enchantment, 50, "arcane")
    out: Dict[str, Callable[[str], str]] = {
        "fire_enchant": fe,
        "ice_enchant": ie,
        "arcane_enchant": ae,
    }
    return out


@functools.lru_cache(maxsize=None)
def memoized_fibonacci(n: int) -> int:
    if n < 0:
        raise ValueError("n must be non-negative")
    if n == 0:
        return 0
    if n == 1:
        return 1
    a = memoized_fibonacci(n - 1)
    b = memoized_fibonacci(n - 2)
    return a + b


def spell_dispatcher() -> Callable[[Any], str]:
    @functools.singledispatch
    def route(x: object) -> str:
        s = "Unknown spell type"
        return s

    @route.register
    def _(x: int) -> str:
        line = f"Damage spell: {x} damage"
        return line

    @route.register
    def _(x: str) -> str:
        line = f"Enchantment: {x}"
        return line

    @route.register
    def _(x: list) -> str:
        cnt = len(x)
        line = f"Multi-cast: {cnt} spells"
        return line

    return route


# helper for partial demo
def charm_line(power: int, element: str, target: str) -> str:
    txt = f"{element} enchantment empowers {target} by {power}"
    return txt


def main() -> None:
    nums: List[int] = [10, 20, 30, 40]
    print("Testing spell reducer...")
    print("Sum:", spell_reducer(nums, "add"))
    print("Product:", spell_reducer(nums, "multiply"))
    print("Max:", spell_reducer(nums, "max"))
    print()
    print("Testing memoized fibonacci...")
    print("Fib(0):", memoized_fibonacci(0))
    print("Fib(1):", memoized_fibonacci(1))
    print("Fib(10):", memoized_fibonacci(10))
    print("Fib(15):", memoized_fibonacci(15))
    print()
    print("Testing spell dispatcher...")
    d = spell_dispatcher()
    print(d(42))
    print(d("fireball"))
    print(d(["bolt", "heal", "shield"]))
    print(d({"oops": 1}))


if __name__ == "__main__":
    main()
