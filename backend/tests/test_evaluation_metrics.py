import pytest

from backend.app.evaluation.metrics import (
    evaluate_recommendations,
)
from backend.app.recommender.ranker import score_meal
from backend.app.schemas.meal import MealOption
from backend.app.schemas.recommendation import (
    RecommendationContext,
)
from backend.app.schemas.user import UserProfile


def make_user(**changes) -> UserProfile:
    data = {
        "user_id": "evaluation_user",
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
        "meal_id": "evaluation_meal",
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


def make_context(**changes) -> RecommendationContext:
    data = {
        "meal_type": "Lunch",
        "target_meal_calories": 600,
        "target_meal_protein_g": 40,
        "top_k": 5,
    }
    data.update(changes)
    return RecommendationContext(**data)


def test_exact_target_produces_perfect_metrics():
    user = make_user()
    context = make_context()
    result = score_meal(
        make_meal(),
        user,
        context,
    )

    metrics = evaluate_recommendations(
        [result],
        user,
        context,
    )

    assert metrics.recommendation_count == 1
    assert metrics.mean_calorie_relative_error == 0
    assert metrics.calorie_within_tolerance_rate == 1
    assert metrics.mean_protein_shortfall_g == 0
    assert metrics.protein_target_hit_rate == 1
    assert metrics.constraint_violation_rate == 0


def test_metrics_are_aggregated_across_recommendations():
    user = make_user()
    context = make_context()

    exact = score_meal(
        make_meal(meal_id="exact"),
        user,
        context,
    )
    weak = score_meal(
        make_meal(
            meal_id="weak",
            calories=900,
            protein_g=20,
        ),
        user,
        context,
    )

    metrics = evaluate_recommendations(
        [exact, weak],
        user,
        context,
    )

    assert metrics.mean_calorie_relative_error == (
        pytest.approx(0.25)
    )
    assert metrics.calorie_within_tolerance_rate == (
        pytest.approx(0.5)
    )
    assert metrics.mean_protein_shortfall_g == (
        pytest.approx(10)
    )
    assert metrics.protein_target_hit_rate == (
        pytest.approx(0.5)
    )


def test_constraint_violations_are_measured():
    user = make_user(budget_per_meal=10)
    context = make_context()

    over_budget = score_meal(
        make_meal(price=12),
        user,
        context,
    )

    metrics = evaluate_recommendations(
        [over_budget],
        user,
        context,
    )

    assert metrics.constraint_violation_rate == 1


def test_empty_results_are_rejected():
    with pytest.raises(
        ValueError,
        match="results must not be empty",
    ):
        evaluate_recommendations(
            [],
            make_user(),
            make_context(),
        )


def test_invalid_calorie_tolerance_is_rejected():
    result = score_meal(
        make_meal(),
        make_user(),
        make_context(),
    )

    with pytest.raises(
        ValueError,
        match=(
            "calorie_tolerance_fraction "
            "must be between 0 and 1"
        ),
    ):
        evaluate_recommendations(
            [result],
            make_user(),
            make_context(),
            calorie_tolerance_fraction=-0.1,
        )