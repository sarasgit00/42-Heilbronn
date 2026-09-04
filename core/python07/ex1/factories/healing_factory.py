from ex0.Creature import Creature
from ex0.CreatureFactory import CreatureFactory
from ex1.creatures.healing import Sproutling, Bloomelle


class HealingCreatureFactory(CreatureFactory):
    def create_base(self) -> Creature:
        return Sproutling()

    def create_evolved(self) -> Creature:
        return Bloomelle()
