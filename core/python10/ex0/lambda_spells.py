# Lamba functions are small anonzmous functions for a one time use
# (throwaway function) They take any number of arguments but have only 1
# expression. It helps to keep the namespace clean and is
# useful with higher order functions like sort, map, filter etc.

from typing import List, Dict


# sorts artefacts after power
def artifact_sorter(artifacts: List[Dict]) -> List[Dict]:
    return sorted(
        artifacts, key=lambda artifact: artifact["power"], reverse=True
    )
# 'return' so return has to be sorted list


# filters mages with enough power
def power_filter(mages: List[Dict], minimum_power: int) -> List[Dict]:
    return list(filter(lambda mage: mage["power"] >= minimum_power, mages))


# adds starts to each spell
def spell_transformer(spell_list: List[str]) -> List[str]:
    return list(map(lambda spell_name: f"* {spell_name} *", spell_list))


# calculates statistiken over mage power
def mage_stats(mages: List[Dict]) -> Dict:
    if len(mages) == 0:
        return {"max_power": 0, "min_power": 0, "avg_power": 0.0}

    power_values = list(map(lambda mage: mage["power"], mages))

    return {
        "max_power": max(power_values),
        "min_power": min(power_values),
        "avg_power": round(sum(power_values) / len(power_values), 2),
    }


def main() -> None:
    print("Testing artifact sorter...")

    artifact_list = [
        {"name": "Crystal Orb", "power": 85, "type": "orb"},
        {"name": "Fire Staff", "power": 92, "type": "staff"},
    ]

    sorted_artifacts = artifact_sorter(artifact_list)

    print(
        f"{sorted_artifacts[0]['name']} ({sorted_artifacts[0]['power']} power)"
        f"comes before "
        f"{sorted_artifacts[1]['name']} ({sorted_artifacts[1]['power']} power)"
    )
    print()
    print("Testing spell transformer...")

    spell_list = ["fireball", "heal", "shield"]
    transformed_spells = spell_transformer(spell_list)

    print(" ".join(transformed_spells))


if __name__ == "__main__":
    main()
