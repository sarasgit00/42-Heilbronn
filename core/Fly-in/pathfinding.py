# BFS: Der BFS-Algorithmus (Breadth-First Search / Breitensuche) ist ein
# fundamentaler Suchalgorithmus, der Bäume oder Graphen schichtweise
# durchsucht. Er startet bei einem Wurzelknoten und prüft alle direkten
# Nachbarn, bevor er eine Ebene tiefer geht. Dies macht ihn ideal, um den
# kürzesten Weg in ungewichteten Netzwerken zu finden

"""
Pathfinding Module
This module implements the Breadth-First Search (BFS) algorithm to find the
shortest path between two zones in an unweighted graph.
"""

from collections import deque
from zone import Zone


def find_next_step(start_zone: Zone, end_zone: Zone) -> Zone | None:
    """Finds the next zone to move to using Breadth-First Search."""
    if start_zone == end_zone:
        return None

    # the queue stores paths liek this: [[Start, Neighbor1, Neighbor2], ...]
    # wir speichern jetzt ein tuple (pfad, Verzoegerung)
    queue = deque([([start_zone], 0)])
    visited = {start_zone}

    while queue:
        # get the current path from the queue
        # wir packen den pfad UND die verzoegerung aus
        path, delay = queue.popleft()

        # wenn noch strafe abzusitzen ist wieder hinten anstellen!!
        if delay > 0:
            queue.append((path, delay - 1))
            continue

        # the last node in the path is the current zone
        current = path[-1]

        # sorting neighbours
        # zonen, die noch platz haben kommen in der Liste nach vorne
        # false (0) kommt vor true (1), freie zonen werden
        # also zuerst! geprueft
        sorted_neighbors = sorted(
            current.neighbors,
            key=lambda z: (
                not z.can_accept_drone(),
                z.zone_type != "priority",
            ),
        )

        # check all neighbors of the current zone (nun sortiert)
        for neighbor in sorted_neighbors:
            # another connstraint: blocked zones cannot be entered
            if neighbor.zone_type == "blocked":
                continue

            if neighbor == end_zone:
                # then we found the shortest path
                # yhe first element after the start is the next step
                return path[1] if len(path) > 1 else neighbor

            if neighbor not in visited:
                visited.add(neighbor)
                # create a new path and add it to the queue
                new_path = list(path)
                new_path.append(neighbor)

                # strafe berechnen und mit in den queue geben
                extra_delay = 1 if neighbor.zone_type == "restricted" else 0
                queue.append((new_path, extra_delay))

    return None
