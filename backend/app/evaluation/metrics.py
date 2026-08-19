from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from statistics import mean

from backend.app.recommender.constraints import (
    evaluate_meal_constraints,
)
from backend.app.recommender.ranker import RankedMeal
from backend.app.schemas.recommendation import (
    RecommendationContext,
)
from backend.app.schemas.user import UserProfile


@dataclass(frozen=True)
class OfflineEvaluationMetrics:
    recommendation_count: int
    mean_rank_score: float
    mean_calorie_relative_error: float
    calorie_within_tolerance_rate: float
    mean_protein_shortfall_g: float
    protein_target_hit_rate: float
    constraint_violation_rate: float


def evaluate_recommendations(
    results: Sequence[RankedMeal],
    user: UserProfile,
    context: RecommendationContext,
    calorie_tolerance_fraction: float = 0.20,
    distances_by_meal_id: Mapping[str, float] | None = None,
) -> OfflineEvaluationMetrics:
    if not results:
        raise ValueError("results must not be empty")

    if not 0 <= calorie_tolerance_fraction <= 1:
        raise ValueError(
            "calorie_tolerance_fraction must be between 0 and 1"
        )

    calorie_relative_errors = []
    protein_shortfalls = []
    calorie_hits = 0
    protein_hits = 0
    constraint_violations = 0

    for result in results:
        meal = result.meal

        if meal.calories is None or meal.protein_g is None:
            raise ValueError(
                "ranked meals must include calories and protein"
            )

        calorie_relative_error = (
            abs(
                meal.calories
                - context.target_meal_calories
            )
            / context.target_meal_calories
        )
        calorie_relative_errors.append(
            calorie_relative_error
        )

        if (
            calorie_relative_error
            <= calorie_tolerance_fraction
        ):
            calorie_hits += 1

        protein_shortfall = max(
            context.target_meal_protein_g
            - meal.protein_g,
            0.0,
        )
        protein_shortfalls.append(protein_shortfall)

        if meal.protein_g >= context.target_meal_protein_g:
            protein_hits += 1

        distance_miles = None
        if distances_by_meal_id is not None:
            distance_miles = distances_by_meal_id.get(
                meal.meal_id
            )

        reasons = evaluate_meal_constraints(
            meal=meal,
            user=user,
            requested_meal_type=context.meal_type,
            distance_miles=distance_miles,
        )

        if reasons:
            constraint_violations += 1

    count = len(results)

    return OfflineEvaluationMetrics(
        recommendation_count=count,
        mean_rank_score=mean(
            result.score for result in results
        ),
        mean_calorie_relative_error=mean(
            calorie_relative_errors
        ),
        calorie_within_tolerance_rate=(
            calorie_hits / count
        ),
        mean_protein_shortfall_g=mean(
            protein_shortfalls
        ),
        protein_target_hit_rate=protein_hits / count,
        constraint_violation_rate=(
            constraint_violations / count
        ),
    )