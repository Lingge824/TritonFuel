from collections.abc import Iterable, Mapping
from dataclasses import dataclass

from backend.app.schemas.meal import MealOption
from backend.app.schemas.user import UserProfile


@dataclass
class ConstraintFilterResult:
    eligible_meals: list[MealOption]
    rejected_reasons: dict[str, list[str]]

    @property
    def filtered_count(self) -> int:
        return len(self.rejected_reasons)


def normalize_values(values: Iterable[str]) -> set[str]:
    return {
        " ".join(value.strip().casefold().split())
        for value in values
    }


def evaluate_meal_constraints(
    meal: MealOption,
    user: UserProfile,
    requested_meal_type: str | None = None,
    distance_miles: float | None = None,
) -> list[str]:
    reasons = []

    if meal.available is False:
        reasons.append("unavailable")

    if meal.calories is None or meal.protein_g is None:
        reasons.append("nutrition_incomplete")

    if user.budget_per_meal is not None:
        if meal.price is None:
            reasons.append("price_unknown")
        elif meal.price > user.budget_per_meal:
            reasons.append("over_budget")

    if requested_meal_type is not None:
        if meal.meal_type is None:
            reasons.append("meal_type_unknown")
        elif normalize_values([meal.meal_type]) != normalize_values(
            [requested_meal_type]
        ):
            reasons.append("meal_type_mismatch")

    if user.allergies:
        if meal.allergens is None:
            reasons.append("allergen_data_unknown")
        else:
            user_allergies = normalize_values(user.allergies)
            meal_allergens = normalize_values(meal.allergens)

            if user_allergies & meal_allergens:
                reasons.append("allergen_conflict")

    if user.dietary_preferences:
        if meal.dietary_tags is None:
            reasons.append("dietary_data_unknown")
        else:
            required_tags = normalize_values(
                user.dietary_preferences
            )
            meal_tags = normalize_values(meal.dietary_tags)

            if not required_tags.issubset(meal_tags):
                reasons.append("dietary_preference_mismatch")

    if user.maximum_distance_miles is not None:
        if distance_miles is None:
            reasons.append("distance_unknown")
        elif distance_miles > user.maximum_distance_miles:
            reasons.append("too_far")

    return reasons


def filter_meals(
    meals: list[MealOption],
    user: UserProfile,
    requested_meal_type: str | None = None,
    distances_by_meal_id: Mapping[str, float] | None = None,
) -> ConstraintFilterResult:
    eligible_meals = []
    rejected_reasons = {}

    for meal in meals:
        distance_miles = None

        if distances_by_meal_id is not None:
            distance_miles = distances_by_meal_id.get(meal.meal_id)

        reasons = evaluate_meal_constraints(
            meal=meal,
            user=user,
            requested_meal_type=requested_meal_type,
            distance_miles=distance_miles,
        )

        if reasons:
            rejected_reasons[meal.meal_id] = reasons
        else:
            eligible_meals.append(meal)

    return ConstraintFilterResult(
        eligible_meals=eligible_meals,
        rejected_reasons=rejected_reasons,
    )