import pandas as pd
from parser import extract_nutrition

menu = pd.read_csv("data/menu_raw.csv")
menu["parsed_nutrition"] = menu["nutrition_info"].apply(extract_nutrition)

nutrition_df = menu["parsed_nutrition"].apply(pd.Series)
menu = pd.concat([menu, nutrition_df], axis=1)
menu = menu.fillna(0)

def label_food(row):
    calories = row["calories"]
    protein = row["protein"]
    fat = row["fat"]
    sugar = row["sugar"]

    if calories == 0:
        return "unknown"

    protein_per_100kcal = protein / calories * 100
    fat_per_100kcal = fat / calories * 100
    sugar_per_100kcal = sugar / calories * 100

    if protein_per_100kcal >= 8:
        return "protein-dense"
    elif calories <= 200 and fat_per_100kcal <= 2 and sugar_per_100kcal <= 5:
        return "light"
    else:
        return "balanced"

menu["fitness_category"] = menu.apply(label_food, axis=1)
menu[["dish_name", "calories", "protein", "fat", "carbs", "sugar", 
    "fitness_category"]].to_csv("data/menu_processed.csv", index=False)
print(menu[["dish_name", "calories", "protein", "fat", "carbs", "sugar", 
    "fitness_category"]])