# decorators wraps + staticmethod

import time
from functools import wraps
from typing import Any, Callable


def spell_timer(fn: Callable[..., Any]) -> Callable[..., Any]:
    @wraps(fn)
    def clock_wrap(*args: Any, **kwargs: Any) -> Any:
        name = fn.__name__
        print(f"Casting {name}...")
        t0 = time.perf_counter()
        out = fn(*args, **kwargs)
        t1 = time.perf_counter()
        diff = t1 - t0
        print(f"Spell completed in {diff:.3f} seconds")
        return out

    return clock_wrap


def power_validator(min_power: int) -> Callable[..., Any]:
    def outer(fn: Callable[..., Any]) -> Callable[..., Any]:
        @wraps(fn)
        def gate(*args: Any, **kwargs: Any) -> Any:
            # grab first int from args (works on methods too i)
            pwr: Any = None
            idx = 0
            while idx < len(args):
                bit = args[idx]
                if isinstance(bit, int) is True:
                    pwr = bit
                    break
                idx = idx + 1
            bad = pwr is None
            low = False
            if bad is False:
                if pwr < min_power:
                    low = True
            if bad or low:
                return "Insufficient power for this spell"
            return fn(*args, **kwargs)

        return gate

    return outer


def retry_spell(max_attempts: int) -> Callable[..., Any]:
    def outer(fn: Callable[..., Any]) -> Callable[..., Any]:
        @wraps(fn)
        def gate(*args: Any, **kwargs: Any) -> Any:
            k = 1
            while k <= max_attempts:
                try:
                    return fn(*args, **kwargs)
                except Exception:
                    if k < max_attempts:
                        print(
                            "Spell failed, retrying... "
                            f"(attempt {k}/{max_attempts})"
                        )
                k = k + 1
            msg = (
                "Spell casting failed after "
                f"{max_attempts} attempts"
            )
            return msg

        return gate

    return outer


# long way on purpose so i can debug in print later if needed
class MageGuild:
    @staticmethod
    def validate_mage_name(name: str) -> bool:
        s = name.strip()
        if len(s) < 3:
            return False
        ok = True
        i = 0
        while i < len(s):
            ch = s[i]
            letter = ch.isalpha()
            space = ch.isspace()
            if letter is False and space is False:
                ok = False
                break
            i = i + 1
        return ok

    @power_validator(min_power=10)
    def cast_spell(self, spell_name: str, power: int) -> str:
        msg = f"Successfully cast {spell_name} with {power} power"
        return msg


@spell_timer
def fireball() -> str:
    time.sleep(0.101)
    return "Fireball cast!"


@retry_spell(max_attempts=3)
def unstable_spell() -> str:
    raise RuntimeError("boom")


@retry_spell(max_attempts=3)
def lucky_spell() -> str:
    return "Waaaaaaagh spelled !"


@power_validator(min_power=10)
def blast(power: int, target: str) -> str:
    return f"Blast hits {target} for {power}"


def main() -> None:
    print("Testing spell timer...")
    print("Result:", fireball())
    print()
    print("Testing retrying spell...")
    print(unstable_spell())
    print(lucky_spell())
    print()
    print("Testing MageGuild...")
    g = MageGuild()
    print(MageGuild.validate_mage_name("Alex"))
    print(MageGuild.validate_mage_name("x1"))
    print(g.cast_spell("Lightning", 15))
    print(g.cast_spell("Lightning", 5))


# print("Testing somethig...")
# print(blast(20, "beepboop"))
# print(blast(3, "beep"))


if __name__ == "__main__":
    main()
