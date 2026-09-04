from ex0.CreatureFactory import CreatureFactory
from ex1 import HealingCreatureFactory, TransformCreatureFactory
from ex1.capabilities.heal import HealCapability
from ex1.capabilities.transform import TransformCapability


def test_healing(factory: CreatureFactory) -> None:
    print("Testing Creature with healing capability")

    base = factory.create_base()
    evo = factory.create_evolved()
    if (
        not isinstance(base, HealCapability)
        or not isinstance(evo, HealCapability)
    ):
        raise TypeError("Factory did not create healing creatures")

    print("base:")
    print(base.describe())
    print(base.attack())
    print(base.heal())

    print("evolved:")
    print(evo.describe())
    print(evo.attack())
    print(evo.heal())


def test_transform(factory: CreatureFactory) -> None:
    print("Testing Creature with transform capability")

    base = factory.create_base()
    evo = factory.create_evolved()
    if not isinstance(base, TransformCapability):
        raise TypeError(
            "Factory did not create transform-capable base creature"
        )
    if not isinstance(evo, TransformCapability):
        raise TypeError(
            "Factory did not create transform-capable evolved creature"
        )

    print("base:")
    print(base.describe())
    print(base.attack())
    print(base.transform())
    print(base.attack())
    print(base.revert())

    print("evolved:")
    print(evo.describe())
    print(evo.attack())
    print(evo.transform())
    print(evo.attack())
    print(evo.revert())


if __name__ == "__main__":
    heal_factory = HealingCreatureFactory()
    transform_factory = TransformCreatureFactory()

    test_healing(heal_factory)
    test_transform(transform_factory)
