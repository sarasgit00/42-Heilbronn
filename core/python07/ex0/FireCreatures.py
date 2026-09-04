from .Creature import Creature


class Flameling(Creature):
    def __init__(self, name: str = "Flameling") -> None:
        # We call the parent constructor with fixed values for this species
        super().__init__(name, "Fire")

    def attack(self) -> str:
        return f"{self.name} uses Ember!"


class Pyrodon(Creature):
    def __init__(self, name: str = "Pyrodon") -> None:
        super().__init__(name, "Fire/Flying")

    def attack(self) -> str:
        return f"{self.name} uses Flamethrower!"
