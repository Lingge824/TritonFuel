import pandas as pd
from parser import extract_nutrition

menu = pd.read_csv("data/menu_raw.csv")

menu["parsed_nutrition"] = menu["nutrition_text"].apply(extract_nutrition)

nutrition_df = menu["parsed_nutrition"].apply(pd.Series)
menu = pd.concat([menu, nutrition_df], axis=1)

menu = menu.fillna(0)

menu = menu.rename(columns={
    "protein": "protein_g",
    "fat": "fat_g",
    "carbs": "carbs_g",
    "sugar": "sugar_g",
    "fiber": "fiber_g"
})

menu["protein_per_100kcal"] = menu.apply(
    lambda row: (row["protein_g"] / row["calories"] * 100) if row["calories"] > 0 else 0,
    axis=1
)

menu["sugar_per_100kcal"] = menu.apply(
    lambda row: (row["sugar_g"] / row["calories"] * 100) if row["calories"] > 0 else 0,
    axis=1
)

menu["fiber_per_100kcal"] = menu.apply(
    lambda row: (row["fiber_g"] / row["calories"] * 100) if row["calories"] > 0 else 0,
    axis=1
)

menu["is_high_protein"] = menu["protein_per_100kcal"] >= 5.5
menu["is_high_sugar"] = menu["sugar_g"] >= 10
menu["is_high_sodium"] = menu["sodium_mg"] >= 800

menu["is_cut_friendly"] = (
    (menu["calories"] <= 500) &
    (menu["protein_per_100kcal"] >= 3.5) &
    (menu["sugar_g"] <= 8)
)

menu["is_bulk_friendly"] = (
    (menu["calories"] >= 500) &
    (menu["protein_g"] >= 30)
)

menu["gym_score"] = (
    menu["protein_g"] * 2
    + menu["fiber_g"] * 1.5
    - menu["sugar_g"] * 1.5
    - menu["fat_g"] * 0.5
    - menu["calories"] / 100
    - menu["sodium_mg"] / 1000
)

final_columns = [
    "date",
    "dining_hall",
    "meal_period",
    "dish_name",
    "nutrition_text",
    "calories",
    "protein_g",
    "fat_g",
    "carbs_g",
    "sugar_g",
    "fiber_g",
    "sodium_mg",
    "protein_per_100kcal",
    "sugar_per_100kcal",
    "fiber_per_100kcal",
    "is_high_protein",
    "is_high_sugar",
    "is_high_sodium",
    "is_cut_friendly",
    "is_bulk_friendly",
    "gym_score"
]

processed_menu = menu[final_columns].sort_values(by="gym_score", ascending=False)

processed_menu.to_csv("data/menu_processed.csv", index=False)

print(processed_menu)

print("\nTop 3 dishes by gym score:")
print(processed_menu[["dish_name", "gym_score"]].head(3))

print("\nBottom 3 dishes by gym score:")
print(processed_menu[["dish_name", "gym_score"]].tail(3))

print("\nHigh sugar dishes:")
print(processed_menu[processed_menu["is_high_sugar"]][["dish_name", "sugar_g"]])

print("\nHigh sodium dishes:")
print(processed_menu[processed_menu["is_high_sodium"]][["dish_name", "sodium_mg"]])

print("\nCut-friendly dishes:")
print(processed_menu[processed_menu["is_cut_friendly"]][["dish_name", "gym_score"]])

print("\nBulk-friendly dishes:")
print(processed_menu[processed_menu["is_bulk_friendly"]][["dish_name", "gym_score"]])