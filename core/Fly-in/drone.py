from zone import Zone


class Drone:
    """ "Drone creation"""

    def __init__(self, drone_id: int, start_zone: Zone) -> None:
        self.drone_id = drone_id
        self.current_zone = start_zone  # hier speichern wir zone obj
        self.current_zone.current_drones.append(self)
        # .append(self) sagt man der Zone: nimm mich ( Drohne) in deine
        # list der anwesenden drohnen auf

        self.target_zone: Zone | None = None  # ziel ffalls in bewegung
        self.turns_left: int = 0  # noch zu fliegende turns

        # Speichert den formatierten Output fuer diesen Turn
        self.action_string: str = ""

    def move_to(self, target_zone: Zone) -> None:
        """Move the drone to a neighbor zone."""

        # Checken ob: ist die zone ein nachbar?
        if target_zone not in self.current_zone.neighbors:
            return

        # checken ob: ist noch platz in der Zzone?
        if not target_zone.can_accept_drone():
            return

        #  checken ob: ist die VERBINDUNG voll?
        # wir holen  kapazitaet fuer diesen speziellen nachbarn aus dem dict
        link_cap = self.current_zone.neighbors[target_zone]

        # neu: checken ob: ist Verbindung voll?
        drones_on_route = [
            d
            for d in self.current_zone.current_drones
            if getattr(d, "target_zone", None) == target_zone
        ]
        if len(drones_on_route) >= link_cap:
            return

        # neu: starten der bewegung (anstatt sofortige "teleportation')
        self.target_zone = target_zone
        # kosten: restricted = 2, normal/Priority = 1
        self.turns_left = 2 if target_zone.zone_type == "restricted" else 1

    def tick(self) -> None:
        """Handles movement logic per turn."""
        self.action_string = ""
        if self.turns_left > 0:  # is drone in air?? yes, take a turn
            self.turns_left = self.turns_left - 1  # takes a turn
            if self.turns_left == 0:  # if 0, wait and :
                # bewegung abgeschlossen
                if self.target_zone is not None:
                    self.current_zone.current_drones.remove(self)
                    # drone removed itsef from oldzone
                    self.current_zone = self.target_zone
                    # status changed, in new zone now
                    self.target_zone = None  # Ziel wird geloescht, damit
                    # system weiss: drohne ist nicht mehr unterwegs,
                    # sie ist angekommen
                    self.current_zone.current_drones.append(self)
                    self.action_string = (
                        f"D{self.drone_id}-{self.current_zone.name}"
                    )
            else:
                # Drohne fliegt noch zur restricted zone
                if self.target_zone is not None:
                    self.action_string = (
                        f"D{self.drone_id}-{self.current_zone.name}-"
                        f"{self.target_zone.name}"
                    )
