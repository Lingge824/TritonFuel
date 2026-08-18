from backend.app.recommender.constraints import (
    evaluate_meal_constraints,
    filter_meals,
)
from backend.app.schemas.meal import MealOption
from backend.app.schemas.user import UserProfile


def make_user(**changes) -> UserProfile:
    data = {
        "user_id": "user_test",
        "height_cm": 175,
        "weight_kg": 70,
        "age": 20,
        "activity_level": "moderate",
        "fitness_goal": "maintain",
    }
    data.update(changes)
    return UserProfile(**data)


def make_meal(**changes) -> MealOption:
    data = {
        "meal_id": "meal_test",
        "name": "Chicken Bowl",
        "source_type": "campus_dining",
        "source_name": "UCSD Dining",
        "meal_type": "Lunch",
        "price": 8,
        "calories": 600,
        "protein_g": 40,
    }
    data.update(changes)
    return MealOption(**data)


def test_unavailable_meal_is_rejected():
    reasons = evaluate_meal_constraints(
        make_meal(available=False),
        make_user(),
    )

    assert "unavailable" in reasons


def test_meal_over_budget_is_rejected():
    reasons = evaluate_meal_constraints(
        make_meal(price=12),
        make_user(budget_per_meal=10),
    )

    assert "over_budget" in reasons


def test_wrong_meal_type_is_rejected():
    reasons = evaluate_meal_constraints(
        make_meal(meal_type="Breakfast"),
        make_user(),
        requested_meal_type="Lunch",
    )

    assert "meal_type_mismatch" in reasons


def test_allergen_conflict_is_rejected():
    reasons = evaluate_meal_constraints(
        make_meal(allergens=["Peanut"]),
        make_user(allergies=["peanut"]),
    )

    assert "allergen_conflict" in reasons


def test_unknown_allergens_are_rejected_for_allergic_user():
    reasons = evaluate_meal_constraints(
        make_meal(allergens=None),
        make_user(allergies=["peanut"]),
    )

    assert "allergen_data_unknown" in reasons


def test_confirmed_empty_allergens_are_allowed():
    reasons = evaluate_meal_constraints(
        make_meal(allergens=[]),
        make_user(allergies=["peanut"]),
    )

    assert "allergen_conflict" not in reasons
    assert "allergen_data_unknown" not in reasons


def test_missing_nutrition_is_rejected():
    reasons = evaluate_meal_constraints(
        make_meal(protein_g=None),
        make_user(),
    )

    assert "nutrition_incomplete" in reasons


def test_unknown_distance_is_rejected_when_limit_exists():
    reasons = evaluate_meal_constraints(
        make_meal(),
        make_user(maximum_distance_miles=2),
        distance_miles=None,
    )

    assert "distance_unknown" in reasons


def test_filter_separates_eligible_and_rejected_meals():
    eligible_meal = make_meal(
        meal_id="eligible",
        available=True,
    )
    rejected_meal = make_meal(
        meal_id="rejected",
        available=False,
    )

    result = filter_meals(
        [eligible_meal, rejected_meal],
        make_user(),
    )

    assert [meal.meal_id for meal in result.eligible_meals] == [
        "eligible"
    ]
    assert result.rejected_reasons == {
        "rejected": ["unavailable"]
    }
    assert result.filtered_count == 1