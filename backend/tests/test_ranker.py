import pytest

from backend.app.recommender.ranker import (
    HEURISTIC_GOAL_WEIGHTS,
    RANKER_NAME,
    RANKER_VERSION,
    calculate_component_scores,
    rank_meals,
    score_meal,
)
from backend.app.schemas.meal import MealOption
from backend.app.schemas.recommendation import (
    RecommendationContext,
)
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


def make_context(**changes) -> RecommendationContext:
    data = {
        "meal_type": "Lunch",
        "target_meal_calories": 600,
        "target_meal_protein_g": 40,
        "top_k": 5,
    }
    data.update(changes)
    return RecommendationContext(**data)


def test_goal_weights_sum_to_one():
    for weights in HEURISTIC_GOAL_WEIGHTS.values():
        assert sum(weights.values()) == pytest.approx(1.0)


def test_ranker_metadata_is_versioned():
    assert RANKER_NAME == "goal_conditioned_heuristic"
    assert RANKER_VERSION == "v1.1"


def test_exact_target_receives_perfect_core_scores():
    result = score_meal(
        make_meal(),
        make_user(),
        make_context(),
    )

    assert result.component_scores == {
        "calorie_match": 1.0,
        "protein_match": 1.0,
        "protein_density": 1.0,
    }
    assert result.score == pytest.approx(1.0)


def test_optional_components_only_activate_when_configured():
    context = make_context(
        maximum_meal_sodium_mg=800,
        target_meal_fiber_g=10,
    )

    scores = calculate_component_scores(
        make_meal(
            price=8,
            sodium_mg=400,
            fiber_g=5,
        ),
        context,
    )

    assert "price_score" not in scores
    assert scores["sodium_score"] == pytest.approx(0.5)
    assert scores["fiber_score"] == pytest.approx(0.5)


def test_better_target_match_ranks_first_and_respects_top_k():
    ideal = make_meal(
        meal_id="ideal",
        calories=600,
        protein_g=40,
    )
    weak = make_meal(
        meal_id="weak",
        calories=300,
        protein_g=5,
    )

    results = rank_meals(
        [weak, ideal],
        make_user(),
        make_context(top_k=1),
    )

    assert len(results) == 1
    assert results[0].meal.meal_id == "ideal"


def test_equal_scores_use_meal_id_as_stable_tiebreaker():
    meal_b = make_meal(meal_id="meal_b")
    meal_a = make_meal(meal_id="meal_a")

    results = rank_meals(
        [meal_b, meal_a],
        make_user(),
        make_context(),
    )

    assert [
        result.meal.meal_id
        for result in results
    ] == ["meal_a", "meal_b"]


def test_missing_required_nutrition_raises_error():
    with pytest.raises(
        ValueError,
        match="meal calories and protein are required",
    ):
        score_meal(
            make_meal(protein_g=None),
            make_user(),
            make_context(),
        )