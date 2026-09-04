import tkinter as tk
from zone import Zone


class NetworkVisualizer:
    """Visualizes the whole dronemap"""
    def __init__(self, zones: list[Zone]):
        self.root = tk.Tk()
        self.root.title("42 Drone Routing Visualizer")

        # Fenstergröße festlegen
        self.canvas = tk.Canvas(
            self.root, width=1200, height=600, bg="#1e1e1e"
        )
        self.canvas.pack()

        # scaling coordinates for screen
        self.scale = 80  # pixel pro einheit (ein x-schritt ist 80 pixel)
        self.offset_x = 100  # rand links
        self.offset_y = 300  # start in vertikale mitte(wegen y = -1)

        self.drone_texts: dict[str, int] = {}
        # speichert die text-IDs um sie später zu updaten

        self._draw_network(zones)

    def _draw_network(self, zones: list[Zone]) -> None:
        """Draws the lines and circles exactly once during initialization."""
        # Zuerst alle connections (linien) zeichnen (damit sie unter
        # den knoten liegen)
        for zone in zones:
            x1 = zone.x * self.scale + self.offset_x
            y1 = zone.y * self.scale + self.offset_y
            for neighbor in zone.neighbors:
                x2 = neighbor.x * self.scale + self.offset_x
                y2 = neighbor.y * self.scale + self.offset_y
                self.canvas.create_line(
                    x1, y1, x2, y2, fill="#555555", width=3
                )

        # Dann die Zonen (in kreisform) zeichnen
        for zone in zones:
            x = zone.x * self.scale + self.offset_x
            y = zone.y * self.scale + self.offset_y
            r = 25  # radius der kreise

            # anscheinend kennt  Tkinter manche farven nicht (crison)
            # deswegeb fangen das ab, sonst stuerzt Tkinter ab
            try:
                self.canvas.create_oval(
                    x - r,
                    y - r,
                    x + r,
                    y + r,
                    fill=zone.color,
                    outline="white",
                    width=2,
                )
            except tk.TclError:
                self.canvas.create_oval(
                    x - r,
                    y - r,
                    x + r,
                    y + r,
                    fill="gray",
                    outline="white",
                    width=2,
                )

            # Name der zone darüber schreiben
            self.canvas.create_text(
                x, y - 35, text=zone.name, fill="white", font=("Arial", 10)
            )

            # platzhalter für die dronez anzahl erstellen
            text_id = self.canvas.create_text(
                x, y, text="", fill="black", font=("Arial", 14, "bold")
            )
            self.drone_texts[zone.name] = text_id

        # fenster updaten damit es gezeichnet wird

    def update_drones(self, zones: list[Zone]) -> None:
        """is being called in every turn to update the
        numbers in the circles."""
        for zone in zones:
            text_id = self.drone_texts[zone.name]
            amount = len(zone.current_drones)
            # schreib die zahl rein, wenn drohnen da sind, sonst lass eif leer
            display_text = str(amount) if amount > 0 else ""
            self.canvas.itemconfig(text_id, text=display_text)

        # zwingt Tkinter, aennderungen sofort zu zeichnen
        self.root.update()
