import sys
import time

from drone import Drone
from parser import parse_nb_drones_amount, setup_network
from pathfinding import find_next_step
from visualizer import NetworkVisualizer
from zone import Zone


def initialize_drones(nb_drones: int, start_hub: Zone) -> list[Drone]:
    """Creates drones and places them on the start hub."""
    drones = []
    for i in range(nb_drones):
        # erstellen ein neues Drone object
        new_drone = Drone(drone_id=i, start_zone=start_hub)
        drones.append(new_drone)

    return drones


def print_network_state(zones: list[Zone]) -> None:
    """Prints a colored visual representation of the network and
    drone positions."""
    # ANSI Color Codes fuer das Terminal basierend auf der color Eigenschaft
    ansi_colors = {
        "red": "\033[91m",
        "green": "\033[92m",
        "blue": "\033[94m",
        "yellow": "\033[93m",
        "gray": "\033[90m",
        "orange": "\033[38;5;214m",
        "purple": "\033[35m",
        "cyan": "\033[36m",
        "brown": "\033[38;5;94m",
        "maroon": "\033[38;5;52m",
        "gold": "\033[38;5;220m",
        "darkred": "\033[38;5;88m",
        "violet": "\033[38;5;177m",
        "crimson": "\033[38;5;161m",
        "rainbow": "\033[38;5;196m",
        "black": "\033[30m",
        "magenta": "\033[35m",
        "lime": "\033[92m",
    }
    reset = "\033[0m"  # weiss

    print("\n  [Visual Network State]")
    for zone in zones:
        # man holt farbe aus dem dict. wenn keine definiert ist,
        # dann nimm reset (weiss)
        color_code = ansi_colors.get(zone.color.lower(), reset)

        drones_in_zone = [f"D{d.drone_id}" for d in zone.current_drones]
        drones_str = (
            f"[{', '.join(drones_in_zone)}]" if drones_in_zone else "[]"
        )
        print(
            f"  {color_code}➜ {zone.name.ljust(15)} "
            f"({zone.zone_type.ljust(10)}): {drones_str}{reset}"
        )
    print("-" * 40)


if __name__ == "__main__":
    # Wenn ne map uebergeben wird, nutzt man die auch, sonst
    # fallback auf map.txt
    if len(sys.argv) > 1:
        map_file = sys.argv[1]
    else:
        map_file = "map.txt"

    # 1 anzahl der drohnen aus der config lesen
    nb = parse_nb_drones_amount(map_file)

    # 2 welt aufbauen
    all_zones = setup_network(map_file)

    # 3 startzone finden
    start_hub = next((z for z in all_zones if z.is_start), None)

    # ende finden fuer die abbruchbedingung
    end_hub = next((z for z in all_zones if z.is_end), None)

    if start_hub and end_hub and nb > 0:
        # 4 drohnen initialisieren
        drones = initialize_drones(nb, start_hub)

        # visualizer starten
        vis = NetworkVisualizer(all_zones)
        vis.update_drones(all_zones)
        time.sleep(1)  # kurz warten, damit man start zustand auch sieht

        # simulationsschleife
        turn = 0
        while any(d.current_zone != end_hub for d in drones):
            turn = turn + 1

            # algorithm will decide here where drone will go?
            # Logik fuer die Wegfindung der drones
            for drone in drones:
                # Nur wenn die Drohne nicht schon am Ziel ist und
                # gerade nicht fliegt
                if drone.current_zone != end_hub and drone.target_zone is None:
                    next_zone = find_next_step(drone.current_zone, end_hub)
                    if next_zone:
                        drone.move_to(next_zone)

            # jede drone fuehrt ihren tick aus
            turn_output = []
            for drone in drones:
                d: Drone = drone
                d.tick()
                if d.action_string:
                    turn_output.append(d.action_string)

            # ausgabe in einer einzigen zeile pro turn
            if turn_output:
                print(" ".join(turn_output))

            # visuelle und farbige ausgabe vom graphen aufrufen
            print_network_state(all_zones)

            # tkinter fenster updaten und kurz pausieren
            vis.update_drones(all_zones)
            time.sleep(1)  # 1s fuer die bewegung damit man alles langsam

            is_flying = any(d.turns_left > 0 for d in drones)
            if not turn_output and not is_flying:
                print(
                    "\nError: Network disconnected or drones deadlocked!",
                    file=sys.stderr,
                )
                break

        print()
        print(f"Simulation successfully finished with {turn} turns!")
        # to not close the visualizer immediately:
        print("Hint: close the visualizer window to exit the program.")
        vis.root.mainloop()

    else:
        print("Error: Start or end hub not found or no drones defined!")
