import pytest
from pydantic import ValidationError

from backend.app.data.loaders import build_meal_id, load_seed_meals
from backend.app.schemas.meal import MealOption


def valid_meal_data() -> dict:
    return {
        "meal_id": "meal_test",
        "name": "Chicken Bowl",
        "source_type": "campus_dining",
        "source_name": "UCSD Dining",
    }


def test_loads_all_seed_meals():
    meals = load_seed_meals()

    assert len(meals) == 292


def test_loaded_meal_ids_are_unique():
    meals = load_seed_meals()
    meal_ids = [meal.meal_id for meal in meals]

    assert len(meal_ids) == len(set(meal_ids))


def test_missing_categories_become_none():
    meals = load_seed_meals()
    missing_count = sum(meal.category is None for meal in meals)

    assert missing_count == 43


def test_meal_id_is_stable_after_text_normalization():
    first_id = build_meal_id(
        "UCSD Dining",
        "64 Degrees",
        "Taqueria",
        "Breakfast",
        "Chicken Bowl",
    )

    second_id = build_meal_id(
        "  ucsd dining  ",
        "64 DEGREES",
        "taqueria",
        "breakfast",
        "chicken   bowl",
    )

    assert first_id == second_id


def test_empty_meal_id_is_rejected():
    data = valid_meal_data()
    data["meal_id"] = ""

    with pytest.raises(ValidationError):
        MealOption(**data)


def test_negative_calories_are_rejected():
    data = valid_meal_data()
    data["calories"] = -100

    with pytest.raises(ValidationError):
        MealOption(**data)


def test_invalid_latitude_is_rejected():
    data = valid_meal_data()
    data["latitude"] = 100

    with pytest.raises(ValidationError):
        MealOption(**data)


def test_unknown_safety_fields_remain_none():
    meal = MealOption(**valid_meal_data())

    assert meal.available is None
    assert meal.allergens is None