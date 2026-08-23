from backend.app.evaluation.metrics import (
    evaluate_recommendations,
)
from collections import Counter

from backend.app.data.loaders import load_seed_meals
from backend.app.recommender.constraints import filter_meals
from backend.app.recommender.ranker import (
    RANKER_NAME,
    RANKER_VERSION,
    rank_meals,
)
from backend.app.schemas.recommendation import (
    RecommendationContext,
)
from backend.app.schemas.user import UserProfile


FITNESS_GOALS = ("cut", "maintain", "bulk")


def make_user(fitness_goal: str) -> UserProfile:
    return UserProfile(
        user_id=f"demo_{fitness_goal}",
        height_cm=175,
        weight_kg=70,
        age=20,
        activity_level="moderate",
        fitness_goal=fitness_goal,
        budget_per_meal=8,
    )


def make_context() -> RecommendationContext:
    return RecommendationContext(
        meal_type="Lunch",
        target_meal_calories=600,
        target_meal_protein_g=40,
        top_k=5,
    )


def format_location(meal) -> str:
    dining_hall = getattr(meal, "dining_hall", None)

    if dining_hall:
        return dining_hall

    return meal.source_name


def main() -> None:
    meals = load_seed_meals()
    context = make_context()

    filter_result = filter_meals(
        meals=meals,
        user=make_user("maintain"),
        requested_meal_type=context.meal_type,
    )
    eligible_meals = filter_result.eligible_meals
    calorie_tolerance_fraction = 0.20

    calorie_target_candidates = [
        meal
        for meal in eligible_meals
        if (
            abs(
                meal.calories
                - context.target_meal_calories
            )
            / context.target_meal_calories
            <= calorie_tolerance_fraction
        )
    ]

    protein_target_candidates = [
        meal
        for meal in eligible_meals
        if meal.protein_g
        >= context.target_meal_protein_g
    ]

    joint_target_candidates = [
        meal
        for meal in eligible_meals
        if (
            abs(
                meal.calories
                - context.target_meal_calories
            )
            / context.target_meal_calories
            <= calorie_tolerance_fraction
            and meal.protein_g
            >= context.target_meal_protein_g
        )
    ]

    highest_protein_meal = max(
        eligible_meals,
        key=lambda meal: meal.protein_g,
    )

    print("\nCandidate-pool feasibility:")
    print(
        "  calorie_target_candidates="
        f"{len(calorie_target_candidates)}"
    )
    print(
        "  protein_target_candidates="
        f"{len(protein_target_candidates)}"
    )
    print(
        "  joint_target_candidates="
        f"{len(joint_target_candidates)}"
    )
    print(
        "  highest_protein_meal="
        f"{highest_protein_meal.name}, "
        f"{highest_protein_meal.calories:.0f} kcal, "
        f"{highest_protein_meal.protein_g:.1f}g protein"
    )

    reason_counts = Counter(
        reason
        for reasons in filter_result.rejected_reasons.values()
        for reason in reasons
    )

    print(f"Ranker: {RANKER_NAME} {RANKER_VERSION}")
    print(f"Total meals: {len(meals)}")
    print(
        f"Eligible meals: "
        f"{len(filter_result.eligible_meals)}"
    )
    print(
        f"Rejection reasons: "
        f"{dict(reason_counts)}"
    )

    for goal in FITNESS_GOALS:
        user = make_user(goal)

        ranked_meals = rank_meals(
            meals=filter_result.eligible_meals,
            user=user,
            context=context,
        )

        print(f"\n===== GOAL: {goal.upper()} =====")

        for position, result in enumerate(
            ranked_meals,
            start=1,
        ):
            meal = result.meal
            price = (
                f"${meal.price:.2f}"
                if meal.price is not None
                else "unknown"
            )

            components = ", ".join(
                f"{name}={score:.3f}"
                for name, score
                in result.component_scores.items()
            )

            print(
                f"{position}. {meal.name} "
                f"[{format_location(meal)}]\n"
                f"   id={meal.meal_id}\n"
                f"   score={result.score:.3f}, "
                f"price={price}, "
                f"calories={meal.calories:.0f}, "
                f"protein={meal.protein_g:.1f}g\n"
                f"   components: {components}"
            )

        metrics = evaluate_recommendations(
            results=ranked_meals,
            user=user,
            context=context,
        )

        print("\nEvaluation metrics:")
        print(
            "  recommendation_count="
            f"{metrics.recommendation_count}"
        )
        print(
            "  mean_rank_score="
            f"{metrics.mean_rank_score:.3f}"
        )
        print(
            "  mean_calorie_relative_error="
            f"{metrics.mean_calorie_relative_error:.3f}"
        )
        print(
            "  calorie_within_tolerance_rate="
            f"{metrics.calorie_within_tolerance_rate:.3f}"
        )
        print(
            "  mean_protein_shortfall_g="
            f"{metrics.mean_protein_shortfall_g:.1f}"
        )
        print(
            "  protein_target_hit_rate="
            f"{metrics.protein_target_hit_rate:.3f}"
        )
        print(
            "  constraint_violation_rate="
            f"{metrics.constraint_violation_rate:.3f}"
        )


if __name__ == "__main__":
    main()