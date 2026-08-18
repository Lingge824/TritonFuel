import hashlib
from pathlib import Path

import pandas as pd

from backend.app.schemas.meal import MealOption


DEFAULT_SEED_PATH = (
    Path(__file__).resolve().parents[3]
    / "data"
    / "64degrees_full.csv"
)


def normalize_text(value: str) -> str:
    return " ".join(value.strip().casefold().split())


def build_meal_id(
    source_name: str,
    location_name: str,
    station: str,
    meal_type: str,
    name: str,
) -> str:
    identity_parts = [
        source_name,
        location_name,
        station,
        meal_type,
        name,
    ]

    normalized_identity = "|".join(
        normalize_text(part) for part in identity_parts
    )

    digest = hashlib.sha256(
        normalized_identity.encode("utf-8")
    ).hexdigest()[:16]

    return f"meal_{digest}"


def optional_text(value: object) -> str | None:
    if pd.isna(value):
        return None

    return str(value).strip()


def load_seed_meals(
    csv_path: str | Path = DEFAULT_SEED_PATH,
) -> list[MealOption]:
    dataframe = pd.read_csv(csv_path)
    meals = []

    for _, row in dataframe.iterrows():
        name = row["dish_name"]
        location_name = row["dining_hall"]
        station = row["station"]
        meal_type = row["meal_period"]

        meal = MealOption(
            meal_id=build_meal_id(
                source_name="UCSD Dining",
                location_name=location_name,
                station=station,
                meal_type=meal_type,
                name=name,
            ),
            name=name,
            source_type="campus_dining",
            source_name="UCSD Dining",
            source_url=optional_text(row["nutrition_url"]),
            location_name=location_name,
            station=station,
            category=optional_text(row["category"]),
            description=optional_text(row["description"]),
            serving_size=optional_text(row["serving_size"]),
            meal_type=meal_type,
            price=float(row["price"]),
            calories=float(row["calories"]),
            protein_g=float(row["protein_g"]),
            carbs_g=float(row["carbs_g"]),
            fat_g=float(row["fat_g"]),
            sugar_g=float(row["sugar_g"]),
            fiber_g=float(row["fiber_g"]),
            sodium_mg=float(row["sodium_mg"]),
        )

        meals.append(meal)

    return meals