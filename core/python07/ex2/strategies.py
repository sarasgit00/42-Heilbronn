from abc import ABC, abstractmethod

from ex0.Creature import Creature
from ex1.capabilities.heal import HealCapability
from ex1.capabilities.transform import TransformCapability


class InvalidStrategyCreatureError(Exception):
    """Raised when a strategy is applied to an invalid creature."""


class BattleStrategy(ABC):
    @abstractmethod
    def is_valid(self, creature: Creature) -> bool:
        """Return whether the creature can be used by this strategy."""

    @abstractmethod
    def act(self, creature: Creature) -> list[str]:
        """Execute strategy actions and return printed messages."""


class NormalStrategy(BattleStrategy):
    def is_valid(self, creature: Creature) -> bool:
        return isinstance(creature, Creature)

    def act(self, creature: Creature) -> list[str]:
        if not self.is_valid(creature):
            raise InvalidStrategyCreatureError(
                f"Invalid Creature '{creature.name}' for this normal strategy"
            )
        return [creature.attack()]


class AggressiveStrategy(BattleStrategy):
    def is_valid(self, creature: Creature) -> bool:
        return isinstance(creature, TransformCapability)

    def act(self, creature: Creature) -> list[str]:
        if not isinstance(creature, TransformCapability):
            raise InvalidStrategyCreatureError(
                (
                    f"Invalid Creature '{creature.name}' "
                    "for this aggressive strategy"
                )
            )
        transform_creature = creature
        return [
            transform_creature.transform(),
            transform_creature.attack(),
            transform_creature.revert(),
        ]


class DefensiveStrategy(BattleStrategy):
    def is_valid(self, creature: Creature) -> bool:
        return isinstance(creature, HealCapability)

    def act(self, creature: Creature) -> list[str]:
        if not isinstance(creature, HealCapability):
            raise InvalidStrategyCreatureError(
                (
                    f"Invalid Creature '{creature.name}' "
                    "for this defensive strategy"
                )
            )
        healing_creature = creature
        return [healing_creature.attack(), healing_creature.heal()]
