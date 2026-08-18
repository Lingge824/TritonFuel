from dataclasses import dataclass

from backend.app.schemas.meal import MealOption
from backend.app.schemas.recommendation import (
    RecommendationContext,
)
from backend.app.schemas.user import UserProfile


RANKER_NAME = "goal_conditioned_heuristic"
RANKER_VERSION = "v1.1"


# v1.1 removes price from ranking because budget is already
# enforced as a hard constraint. Remaining weights are
# proportionally normalized from v1.
HEURISTIC_GOAL_WEIGHTS = {
    "cut": {
        "calorie_match": 0.30 / 0.90,
        "protein_match": 0.25 / 0.90,
        "protein_density": 0.20 / 0.90,
        "sodium_score": 0.05 / 0.90,
        "fiber_score": 0.10 / 0.90,
    },
    "maintain": {
        "calorie_match": 0.30 / 0.90,
        "protein_match": 0.30 / 0.90,
        "protein_density": 0.15 / 0.90,
        "sodium_score": 0.10 / 0.90,
        "fiber_score": 0.05 / 0.90,
    },
    "bulk": {
        "calorie_match": 0.35 / 0.90,
        "protein_match": 0.35 / 0.90,
        "protein_density": 0.05 / 0.90,
        "sodium_score": 0.10 / 0.90,
        "fiber_score": 0.05 / 0.90,
    },
}


@dataclass(frozen=True)
class RankedMeal:
    meal: MealOption
    score: float
    component_scores: dict[str, float]
    weighted_contributions: dict[str, float]


def clamp_score(value: float) -> float:
    return max(0.0, min(value, 1.0))


def calculate_component_scores(
    meal: MealOption,
    context: RecommendationContext,
) -> dict[str, float]:
    if meal.calories is None or meal.protein_g is None:
        raise ValueError("meal calories and protein are required")

    calorie_match = clamp_score(
        1
        - abs(
            meal.calories
            - context.target_meal_calories
        )
        / context.target_meal_calories
    )

    protein_match = clamp_score(
        meal.protein_g
        / context.target_meal_protein_g
    )

    target_protein_density = (
        context.target_meal_protein_g
        / context.target_meal_calories
        * 100
    )

    meal_protein_density = (
        meal.protein_g / meal.calories * 100
        if meal.calories > 0
        else 0
    )

    scores = {
        "calorie_match": calorie_match,
        "protein_match": protein_match,
        "protein_density": clamp_score(
            meal_protein_density
            / target_protein_density
        ),
    }


    if context.maximum_meal_sodium_mg is not None:
        scores["sodium_score"] = (
            clamp_score(
                1
                - meal.sodium_mg
                / context.maximum_meal_sodium_mg
            )
            if meal.sodium_mg is not None
            else 0.0
        )

    if context.target_meal_fiber_g is not None:
        scores["fiber_score"] = (
            clamp_score(
                meal.fiber_g
                / context.target_meal_fiber_g
            )
            if meal.fiber_g is not None
            else 0.0
        )

    return scores


def score_meal(
    meal: MealOption,
    user: UserProfile,
    context: RecommendationContext,
) -> RankedMeal:
    component_scores = calculate_component_scores(
    meal,
    context,
    )

    configured_weights = HEURISTIC_GOAL_WEIGHTS[
    user.fitness_goal
    ]

    active_weight_total = sum(
        configured_weights[component]
        for component in component_scores
    )

    active_weights = {
        component: (
            configured_weights[component]
            / active_weight_total
        )
        for component in component_scores
    }

    weighted_contributions = {
        component: (
            component_scores[component]
            * active_weights[component]
        )
        for component in component_scores
    }

    total_score = sum(
        weighted_contributions.values()
    )

    return RankedMeal(
        meal=meal,
        score=round(total_score, 6),
        component_scores={
            key: round(value, 6)
            for key, value in component_scores.items()
        },
        weighted_contributions={
            key: round(value, 6)
            for key, value in weighted_contributions.items()
        },
    )


def rank_meals(
    meals: list[MealOption],
    user: UserProfile,
    context: RecommendationContext,
) -> list[RankedMeal]:
    ranked_meals = [
        score_meal(meal, user, context)
        for meal in meals
    ]

    ranked_meals.sort(
        key=lambda result: (
            -result.score,
            result.meal.meal_id,
        )
    )

    return ranked_meals[:context.top_k]