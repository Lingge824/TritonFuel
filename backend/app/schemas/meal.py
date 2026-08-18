from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class MealOption(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    # Identity
    meal_id: str = Field(min_length=1)
    name: str = Field(min_length=1)

    # Source
    source_type: str = Field(min_length=1)
    source_name: str = Field(min_length=1)
    source_url: str | None = None

    # Location and menu metadata
    location_name: str | None = None
    station: str | None = None
    category: str | None = None
    description: str | None = None
    serving_size: str | None = None

    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)

    # Availability
    meal_type: str | None = None
    available: bool | None = None
    available_from: datetime | None = None
    available_until: datetime | None = None

    # Price and nutrition
    price: float | None = Field(default=None, ge=0)
    calories: float | None = Field(default=None, ge=0)
    protein_g: float | None = Field(default=None, ge=0)
    carbs_g: float | None = Field(default=None, ge=0)
    fat_g: float | None = Field(default=None, ge=0)
    sugar_g: float | None = Field(default=None, ge=0)
    fiber_g: float | None = Field(default=None, ge=0)
    sodium_mg: float | None = Field(default=None, ge=0)

    # Dietary metadata
    dietary_tags: list[str] | None = None
    allergens: list[str] | None = None
    ingredients: list[str] | None = None

    last_updated: datetime | None = None