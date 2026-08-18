from pydantic import BaseModel, ConfigDict, Field


class RecommendationContext(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    meal_type: str | None = None

    target_meal_calories: float = Field(gt=0)
    target_meal_protein_g: float = Field(gt=0)

    maximum_meal_sodium_mg: float | None = Field(
        default=None,
        gt=0,
    )
    target_meal_fiber_g: float | None = Field(
        default=None,
        gt=0,
    )

    top_k: int = Field(default=10, ge=1, le=50)