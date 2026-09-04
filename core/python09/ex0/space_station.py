from pydantic import BaseModel, ValidationError, Field
from typing import Optional
from datetime import datetime


class SpaceStation(BaseModel):
    station_id: str = Field(min_length=3, max_length=10)
    name: str = Field(min_length=1, max_length=50)
    crew_size: int = Field(ge=1, le=20)  # >= , >=
    power_level: float = Field(ge=0.0, le=100.0)
    oxygen_level: float = Field(ge=0.0, le=100.0)
    last_maintenance: datetime
    is_operational: bool = True
    notes: Optional[str] = Field(default=None, max_length=200)


def main() -> None:
    print("Space Station Data Validation")
    print("========================================")

    station = SpaceStation(
        station_id="ISS001",
        name="International Space Station",
        crew_size=6,
        power_level=85.5,
        oxygen_level=92.3,
        last_maintenance=datetime(2026, 4, 30, 12, 0, 0),
    )

    # valid case
    station_data = {
        "ID": station.station_id,
        "Name": station.name,
        "Crew": f"{station.crew_size} people",
        "Power": f"{station.power_level}%",
        "Oxygen": f"{station.oxygen_level}%",
        "Status": (
            "Operational" if station.is_operational else "Not Operational"
        ),
        "Last maintenance": station.last_maintenance,
        "Notes": station.notes,
    }

    print("Valid station created:")
    for key, value in station_data.items():  # .items to get values AND keys
        print(f"{key}: {value}")

    print("========================================")

    # invalid case
    try:
        SpaceStation(
            station_id="ISS001",
            name="International Space Station",
            crew_size=40,  # hier ist der error
            power_level=85.5,
            oxygen_level=92.3,
            last_maintenance=datetime(2026, 4, 30, 12, 0, 0),
        )
    except ValidationError as e:
        print("Expected validation error:")
        print(e)


if __name__ == "__main__":
    main()

# python3 -m venv venv
# source venv/bin/activate
# deactivate
# pip install "pydantic>=2"
# pip list
