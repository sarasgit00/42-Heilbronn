# memory deptsh closures thing
# nonlocal is allowed global is bad

from typing import Any, Callable, Dict


# counts calls, first answer is 1
def mage_counter() -> Callable[[], int]:
    clicks = 0

    def bump() -> int:
        nonlocal clicks
        clicks = clicks + 1
        ans = clicks
        return ans

    return bump


# keeps adding to a hidden number
def spell_accumulator(initial_power: int) -> Callable[[int], int]:
    bag = initial_power

    def pour(delta: int) -> int:
        nonlocal bag
        new_val = bag + delta
        bag = new_val
        return new_val

    return pour


# glue prefix + space + item
def enchantment_factory(prefix: str) -> Callable[[str], str]:
    def label(item: str) -> str:
        tmp = prefix + " " + item
        return tmp

    return label


# dict with 2 functios inside, box is kindof "private"
def memory_vault() -> Dict[str, Callable[..., Any]]:
    box: Dict[str, Any] = {}

    def store(key: str, value: Any) -> None:
        box[key] = value

    def recall(key: str) -> Any:
        if key in box:
            val = box[key]
            return val
        msg = "Memory not found"
        return msg

    return {"store": store, "recall": recall}


def main() -> None:
    print("Testing mage counter...")
    counter_a = mage_counter()
    counter_b = mage_counter()
    print("counter_a call 1:", counter_a())
    print("counter_a call 2:", counter_a())
    print("counter_b call 1:", counter_b())
    print()
    print("Testing spell accumulator...")
    acc = spell_accumulator(100)
    print("Base 100, add 20:", acc(20))
    print("Base 100, add 30:", acc(30))
    print()
    print("Testing enchantment factory...")
    mk_flame = enchantment_factory("Flaming")
    mk_cold = enchantment_factory("Frozen")
    print(mk_flame("Sword"))
    print(mk_cold("Shield"))
    print()
    print("Testing memory vault...")
    v = memory_vault()
    v["store"]("secret", 42)
    print("Store 'secret' = 42")
    print("Recall 'secret':", v["recall"]("secret"))
    print("Recall 'unknown':", v["recall"]("unknown"))


if __name__ == "__main__":
    main()
