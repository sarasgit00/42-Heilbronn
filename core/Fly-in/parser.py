import sys
from zone import Zone

# sys um sys.stderr zu benutzen damit der text nicht zum
# normalen output sondern error kanal geschickt wird


def parse_nb_drones_amount(filename: str) -> int:
    """Reads the configuration file and returns the number of drones."""

    try:
        with open(filename, "r") as file:
            for line_num, line in enumerate(file, 1):
                line = line.split("#")[0].strip()
                if not line:
                    continue
                if line.startswith("nb_drones:"):
                    try:
                        # we take number after double point
                        nb = int(line.split(":")[1].strip())
                        return nb
                    except ValueError:
                        print(
                            f"Error in line {line_num}: 'nb_drones' "
                            "value must be a number.",
                            file=sys.stderr,
                        )
                        sys.exit(1)
        # Hier ist die schleife komplett durchgelaufen,
        # ohne dass "nb_drones' gefunden wurde
        raise ValueError("Missing 'nb_drones:' entry.")

    except FileNotFoundError:
        print(f"Error: File '{filename}' not found.", file=sys.stderr)
        sys.exit(1)
    except ValueError as e:
        print(f"Config error: {e}", file=sys.stderr)
        sys.exit(1)


def parse_hubs(filename: str) -> list[Zone]:
    """Reads the file and returns a list of Zone objects."""
    hubs = []
    seen_names = set()
    try:
        with open(filename, "r") as file:
            for line_num, line in enumerate(file, 1):
                line = line.split("#")[0].strip()
                if not line:
                    continue
                if (
                    line.startswith("hub:")
                    or line.startswith("start_hub:")
                    or line.startswith("end_hub:")
                ):
                    try:
                        # Wir splitten die zeile: "hub: name x y"
                        # parts[0] wäre "hub", parts[1] wäre "name"
                        parts = line.split()
                        if len(parts) < 2:
                            raise IndexError("Missing zone name.")

                        name = parts[1]

                        if name in seen_names:
                            print(
                                f"Error in line {line_num}: Duplicate zone "
                                f"name '{name}'.",
                                file=sys.stderr,
                            )
                            sys.exit(1)
                        seen_names.add(name)

                        # defautl values for x and y
                        x = 0
                        y = 0

                        # only if there are coordinates (and not metadata
                        # brackets) we save them as ints
                        if (
                            len(parts) >= 4
                            and "[" not in parts[2]
                            and "[" not in parts[3]
                        ):
                            try:
                                x = int(parts[2])
                                y = int(parts[3])
                            except ValueError:
                                raise ValueError("coordinate is not a number")

                        zone_type = "normal"  # defaultwert
                        color = "gray"  # fallback falls color fehlt, um
                        # fehler zu vermeiden

                        # aenderung, start und ziel duerfen unendlich
                        # viele drohnen aufnehmen
                        if line.startswith("start_hub:") or line.startswith(
                            "end_hub:"
                        ):
                            capacity = 999999
                        else:
                            capacity = 1  # default

                        if "[" in line:
                            metadata = line.split("[")[1].split("]")[0]
                            # metadata ist jz z.b.: "zone=restricted color=red"
                            # Den Teil nach 'zone=' extrahieren:
                            if "zone=" in metadata:
                                zone_type = metadata.split("zone=")[1].split()[
                                    0
                                ]
                            if "color=" in metadata:
                                color = metadata.split("color=")[1].split()[0]
                            if "max_drones=" in metadata:
                                capacity = int(
                                    metadata.split("max_drones=")[1].split()[0]
                                )
                                if capacity <= 0:
                                    print(
                                        f"Error: Invalid capacity {capacity} "
                                        f"for hub '{name}'.",
                                        file=sys.stderr,
                                    )
                                    sys.exit(1)

                        # constraint: invalid type must raise a parsing error
                        if zone_type not in [
                            "normal",
                            "blocked",
                            "restricted",
                            "priority",
                        ]:
                            print(
                                f"Error in line {line_num}: Invalid zone type "
                                f"'{zone_type}' for hub '{name}'.",
                                file=sys.stderr,
                            )
                            sys.exit(1)

                        # erstellen neues Zone Objekt
                        new_zone = Zone(
                            name=name,
                            x=x,
                            y=y,
                            capacity=capacity,
                            zone_type=zone_type,
                            color=color,
                        )

                        if line.startswith("start_hub:"):
                            new_zone.is_start = True
                        if line.startswith("end_hub:"):
                            new_zone.is_end = True

                        hubs.append(new_zone)
                    except (IndexError, ValueError) as e:
                        print(
                            f"Parsing error in file '{filename}' "
                            f"on line {line_num}: {e}",
                            file=sys.stderr,
                        )
                        print(f"-> Problematic line: {line}", file=sys.stderr)
                        sys.exit(1)
    except FileNotFoundError:
        print(f"Error: File '{filename}' not found.", file=sys.stderr)
        sys.exit(1)

    return hubs


def parse_connections(filename: str, zones: list[Zone]) -> None:
    """Reads connections and links the corresponding Zone objects."""
    try:
        with open(filename, "r") as file:
            for line_num, line in enumerate(file, 1):
                line = line.split("#")[0].strip()
                if not line:
                    continue
                if line.startswith("connection:"):
                    try:
                        max_link = 1
                        if "[" in line:
                            metadata = line.split("[")[1].split("]")[0]
                            if "max_link_capacity=" in metadata:
                                max_link = int(
                                    metadata.split("max_link_capacity=")[
                                        1
                                    ].split()[0]
                                )
                        # "connection: hub-roof1" -> wir trennen bei ":"
                        # dann haben wir "hub-roof1", das trennen wir bei "-"
                        raw_con = line.split(":")[1].split("[")[0].strip()

                        if "-" not in raw_con:
                            raise ValueError(
                                "Missing '-' separator between zones."
                            )

                        name1, name2 = raw_con.split("-")

                        # Wir suchen die ZonenObjekte in unserer liste mit,
                        # next, next bedeutet, dass sobald man den namen des
                        # objekt gefunden hat, das objekt dann in zone1 und
                        # zone2 gespeichert wird als neues obj, man AUfHOERT
                        # mit der suche. Wenn du name1 = "hub" hast und danach
                        # das Objekt suchst, ist zone1 das Objekt,
                        # das name="hub" hat.
                        zone1 = next(
                            (z for z in zones if z.name == name1), None
                        )
                        zone2 = next(
                            (z for z in zones if z.name == name2), None
                        )

                        # sicherstellen das beide zonen existieren
                        if not zone1 or not zone2:
                            missing = name1 if not zone1 else name2
                            raise ValueError(
                                f"Zone '{missing}' is referenced in "
                                "connection but does not exist."
                            )

                        if zone1 and zone2:
                            zone1.add_neighbor(zone2, max_link)
                            zone2.add_neighbor(zone1, max_link)
                            # hier koennte man max_link spaeter in einer
                            # eigenschaft der verbindung speichern falls noetig
                    except (IndexError, ValueError) as e:
                        print(
                            f"Connection error in file '{filename}' "
                            f"on line {line_num}: {e}",
                            file=sys.stderr,
                        )
                        print(f"-> Problematic line: {line}", file=sys.stderr)
                        sys.exit(1)
    except FileNotFoundError:
        print(f"Error: File '{filename}' not found.", file=sys.stderr)
        sys.exit(1)


def setup_network(filename: str) -> list[Zone]:
    """Initializes the entire network from the map file."""
    # 1. erst alle hubs (Zonen) erstellen
    all_zones = parse_hubs(filename)

    # 2. dann verbindungen herstellen
    # Wir übergeben die list all_zones, damit parse_connections
    # weiss welche zonen existieren:
    parse_connections(filename, all_zones)
    return all_zones


# returns the list of all zones including the connections of each zone
