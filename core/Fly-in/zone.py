# zone = normal because it doesnt have special attributes
# if drone flies in a normal zone it costs one turn
# the Default (standartwert) of a Zone is without brackets[...], the
# programm will autmatically assume its a normal zone, with brackets
# it will assume its a restricted zone:
# Input:   hub: name x y (ohne Typ) -> Logic: type = "normal"
# Input:   hub: name x y [zone=restricted] -> Logic: type = "restricted"

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from drone import Drone


class Zone:
    """Represents a location in the drone network."""

    def __init__(
        self,
        name: str,
        x: int = 0,  # added coordinates
        y: int = 0,
        capacity: int = 1,
        zone_type: str = "normal",
        color: str = "",
    ) -> None:
        """Initializes a new zone with a name and type."""
        self.name = name
        self.x = x  # saving coordinate
        self.y = y
        self.zone_type = zone_type
        self.color = color
        self.capacity = capacity  # macimale anzahl von drohnen

        self.is_start: bool = False
        self.is_end: bool = False

        self.current_drones: list["Drone"] = (
            []
        )  # liste der drohnen, die gerade hier sind
        # dictionary speichert Nachbarzone als Key und kapazitaet als Value
        self.neighbors: dict["Zone", int] = {}  # we save verbundene Zonen here
        # wir benutzen "" bei list["Zone"], weil Zone grad noch aufgebaut wird

    def add_neighbor(self, other_zone: "Zone", link_capacity: int = 1) -> None:
        """Adds a neighbor to this zone (both directiond)."""
        if other_zone not in self.neighbors:
            self.neighbors[other_zone] = link_capacity

    def __repr__(self) -> str:
        """Helper to print the object nicely."""
        return f"Zone({self.name}, {self.zone_type})"

    def can_accept_drone(self) -> bool:
        """Looks and inspects if theres space for an additional drone"""
        return len(self.current_drones) < self.capacity
