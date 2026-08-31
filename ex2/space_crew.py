from enum import Enum
from pydantic import BaseModel, Field, model_validator, ValidationError
from datetime import datetime
from typing import List


class Rank(Enum):
    CADET = "cadet"
    OFFICER = "officer"
    LIEUTENANT = "lieutenant"
    CAPTAIN = "captain"
    COMMANDER = "commander"


class CrewMember(BaseModel):
    member_id: str = Field(min_length=3, max_length=10)
    name: str = Field(min_length=2, max_length=50)
    rank: Rank
    age: int = Field(ge=18, le=80)
    specialization: str = Field(min_length=3, max_length=30)
    years_experience: int = Field(ge=0, le=50)
    is_active: bool = Field(default=True)


class SpaceMission(BaseModel):
    mission_id: str = Field(min_length=5, max_length=15)
    mission_name: str = Field(min_length=3, max_length=100)
    destination: str = Field(min_length=3, max_length=50)
    launch_date: datetime
    duration_days: int = Field(ge=1, le=3650)
    crew: List[CrewMember] = Field(min_length=1, max_length=12)
    mission_status: str = Field(default="planned")
    budget_millions: float = Field(ge=1.0, le=10000.0)

    @model_validator(mode="after")
    def validate_mission(self) -> "SpaceMission":
        if not self.mission_id.startswith("M"):
            raise ValueError("Mission ID must start with 'M'")
        has_leader = False
        for member in self.crew:
            if not member.is_active:
                raise ValueError("All crew members must be active")
            if member.rank == Rank.COMMANDER or member.rank == Rank.CAPTAIN:
                has_leader = True
        if has_leader is False:
            raise ValueError("Must have at least one Commander or Captain")
        experienced_crew = 0
        for member in self.crew:
            if member.years_experience >= 5:
                experienced_crew += 1
        if (self.duration_days > 365
                and experienced_crew < len(self.crew) * 0.5):
            raise ValueError("Long missions (> 365 days) need 50% "
                             "experienced crew (5+ years)")
        return self


if __name__ == "__main__":
    print("Space Mission Crew Validation")
    print("=========================================")
    print("Valid mission created:")
    commander = CrewMember(
        member_id="C001",
        name="Sarah Connor",
        rank=Rank.COMMANDER,
        age=45,
        specialization="Mission Command",
        years_experience=15
    )
    lieutenant = CrewMember(
        member_id="L001",
        name="John Smith",
        rank=Rank.LIEUTENANT,
        age=32,
        specialization="Navigation",
        years_experience=6
    )
    officer = CrewMember(
        member_id="O001",
        name="Alice Johnson",
        rank=Rank.OFFICER,
        age=28,
        specialization="Engineering",
        years_experience=3
    )
    valid_mission = SpaceMission(
        mission_name="Mars Colony Establishment",
        mission_id="M2024_MARS",
        destination="Mars",
        duration_days=900,
        budget_millions=2500.0,
        launch_date=datetime(2026, 8, 20, 10, 30),
        crew=[commander, lieutenant, officer]
    )
    print(f"Mission: {valid_mission.mission_name}")
    print(f"ID: {valid_mission.mission_id}")
    print(f"Destination: {valid_mission.destination}")
    print(f"Duration: {valid_mission.duration_days} days")
    print(f"Budget: {valid_mission.budget_millions}M")
    print(f"Crew size: {len(valid_mission.crew)}")
    print("Crew Members:")
    print(f"- {commander.name} ({commander.rank}) - "
          f"{commander.specialization}")
    print(f"- {lieutenant.name} ({lieutenant.rank}) - "
          f"{lieutenant.specialization}")
    print(f"- {officer.name} ({officer.rank}) - {officer.specialization}")
    print()
    print("=========================================")
    print("Expected validation error:")
    try:
        invalid_mission = SpaceMission(
                mission_name="Mars Colony Establishment",
                mission_id="M2024_MARS",
                destination="Mars",
                duration_days=900,
                budget_millions=2500.0,
                launch_date=datetime(2026, 8, 20, 10, 30),
                crew=[lieutenant, officer]
            )
    except ValidationError as e:
        print(e.errors()[0]["msg"])
