from ex0.Creature import Creature
from ex0.CreatureFactory import CreatureFactory
from ex1.creatures.transforming import Shiftling, Morphagon


class TransformCreatureFactory(CreatureFactory):
    def create_base(self) -> Creature:
        return Shiftling()

    def create_evolved(self) -> Creature:
        return Morphagon()
