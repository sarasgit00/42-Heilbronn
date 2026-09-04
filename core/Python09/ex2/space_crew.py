from enum import Enum
from pydantic import BaseModel, Field, model_validator, ValidationError
from datetime import datetime
from typing import List
from typing_extensions import Self


# rank mit enum pflicht
class Rank(Enum):
    CADET = "cadet"
    OFFICER = "officer"
    LIEUTENANT = "lieutenant"
    CAPTAIN = "captain"
    COMMANDER = "commander"


# Crewmember class
class CrewMember(BaseModel):
    member_id: str = Field(min_length=3, max_length=10)
    name: str = Field(min_length=2, max_length=50)
    rank: Rank
    age: int = Field(ge=18, le=80)
    specialization: str = Field(min_length=3, max_length=30)
    years_experience: int = Field(ge=0, le=50)
    is_active: bool = True


# spacemission class
class SpaceMission(BaseModel):
    mission_id: str = Field(min_length=5, max_length=15)
    mission_name: str = Field(min_length=3, max_length=100)
    destination: str = Field(min_length=3, max_length=50)
    launch_date: datetime
    duration_days: int = Field(ge=1, le=3650)
    crew: List[CrewMember]
    mission_status: str = "planned"
    budget_millions: float = Field(ge=1.0, le=10000.0)

    # validation ruling
    @model_validator(mode='after')
    def validate_mission(self) -> Self:
        if not self.mission_id.startswith("M"):
            raise ValueError("Mission ID must start with 'M'")

        # must have commander/captain
        has_leader = any(
            member.rank in (Rank.CAPTAIN, Rank.COMMANDER)
            for member in self.crew
        )
        if not has_leader:
            raise ValueError(
                "Mission must have at least one Commander or Captain"
            )

        # long missions need experienced crew
        if self.duration_days > 365:
            experienced = sum(
                1 for member in self.crew if member.years_experience >= 5
            )
            if experienced < len(self.crew) / 2:
                raise ValueError(
                    "Long missions (> 365 days) require 50%"
                    "experienced crew (5+ years)"
                )

        # all crew must be active
        if not all(member.is_active for member in self.crew):
            raise ValueError("All crew members must be active")

        return self


def print_mission(mission: SpaceMission) -> None:
    print("Valid mission created:")
    print(f"Mission: {mission.mission_name}")
    print(f"ID: {mission.mission_id}")
    print(f"Destination: {mission.destination}")
    print(f"Duration: {mission.duration_days} days")
    print(f"Budget: ${mission.budget_millions}M")
    print(f"Crew size: {len(mission.crew)}")

    print("Crew members:")
    for member in mission.crew:
        print(
            f"- {member.name} ({member.rank.value}) - {member.specialization}"
        )


def main() -> None:
    print("Space Mission Crew Validation")
    print("=" * 40)

    # VALID MISSION
    try:
        mission = SpaceMission(
            mission_id="M2024_MARS",
            mission_name="Mars Colony Establishment",
            destination="Mars",
            launch_date=datetime(2026, 5, 1, 10, 0, 0),
            duration_days=900,
            budget_millions=2500.0,
            crew=[
                CrewMember(
                    member_id="M100",
                    name="Sarah Connor",
                    rank=Rank.COMMANDER,
                    age=25,
                    specialization="Mission Command",
                    years_experience=50,
                    is_active=True,
                ),
                CrewMember(
                    member_id="M200",
                    name="John Smith",
                    rank=Rank.CADET,
                    age=42,
                    specialization="Navigation",
                    years_experience=5,
                    is_active=True,
                ),
                CrewMember(
                    member_id="M300",
                    name="Alice Johnson",
                    rank=Rank.OFFICER,
                    age=27,
                    specialization="Engineering",
                    years_experience=7,
                    is_active=True,
                ),
            ],
        )

        print_mission(mission)

    except ValidationError as e:
        print(e)

    print("=" * 40)

    # invakid missiomn
    try:
        SpaceMission(
            mission_id="M2026_MARS",
            mission_name="Invalid Misson",
            destination="Mars",
            launch_date=datetime(2026, 5, 1, 10, 0, 0),
            duration_days=900,
            budget_millions=2500.0,
            crew=[
                CrewMember(
                    member_id="M001",
                    name="Bob",
                    rank=Rank.OFFICER,  # issue here
                    age=30,
                    specialization="Engineering",
                    years_experience=6,
                    is_active=True,
                )
            ],
        )

    except ValidationError as e:
        print("Expected validation error:")
        print(e)


if __name__ == "__main__":
    main()
