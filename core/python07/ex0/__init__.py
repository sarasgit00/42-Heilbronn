from .CreatureFactory import CreatureFactory
from .ConcreteFactories import FlameFactory, AquaFactory

# We only export the base classes and the factories.
__all__ = ["CreatureFactory", "FlameFactory", "AquaFactory"]
