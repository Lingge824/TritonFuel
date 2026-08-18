from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


ActivityLevel = Literal[
    "sedentary",
    "light",
    "moderate",
    "active",
    "very_active",
]

FitnessGoal = Literal[
    "cut",
    "maintain",
    "bulk",
]


class UserProfile(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    user_id: str = Field(min_length=1)

    height_cm: float = Field(gt=0)
    weight_kg: float = Field(gt=0)
    age: int = Field(ge=13, le=120)
    gender: str | None = None

    activity_level: ActivityLevel
    fitness_goal: FitnessGoal

    daily_calorie_target: float | None = Field(default=None, gt=0)
    daily_protein_target: float | None = Field(default=None, gt=0)

    dietary_preferences: list[str] = Field(default_factory=list)
    allergies: list[str] = Field(default_factory=list)
    disliked_foods: list[str] = Field(default_factory=list)
    preferred_cuisines: list[str] = Field(default_factory=list)

    budget_per_meal: float | None = Field(default=None, gt=0)
    maximum_distance_miles: float | None = Field(default=None, gt=0)

    current_location_lat: float | None = Field(
        default=None,
        ge=-90,
        le=90,
    )
    current_location_lon: float | None = Field(
        default=None,
        ge=-180,
        le=180,
    )