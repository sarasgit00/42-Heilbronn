from ex0 import FlameFactory, AquaFactory, CreatureFactory


def test_factory(factory: CreatureFactory) -> None:
    print("Testing factory")

    # We don't know if it's Fire or Water, we just know it's a factory!
    base = factory.create_base()
    evolved = factory.create_evolved()

    print(base.describe())
    print(base.attack())
    print(evolved.describe())
    print(evolved.attack())
    print()


def test_battle(f1: CreatureFactory, f2: CreatureFactory) -> None:
    print("Testing battle")
    c1 = f1.create_base()
    c2 = f2.create_base()

    print(c1.describe())
    print("vs.")
    print(c2.describe())
    print("fight!")
    print(c1.attack())
    print(c2.attack())


if __name__ == "__main__":
    # 1. Instantiate the factories
    fire_factory = FlameFactory()
    water_factory = AquaFactory()

    # 2. Verify they work
    test_factory(fire_factory)
    test_factory(water_factory)

    # 3. Make them fight
    test_battle(fire_factory, water_factory)
