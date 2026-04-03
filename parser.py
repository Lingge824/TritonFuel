import re

def extract_nutrition(text):
    nutrition = {}

    kcal_match = re.search(r"(\d+)\s*kcal", text.lower())
    if kcal_match:
        nutrition["calories"] = int(kcal_match.group(1))

    protein_match = re.search(r"(\d+)\s*g\s*protein", text.lower())
    if protein_match:
        nutrition["protein"] = int(protein_match.group(1))

    fat_match = re.search(r"(\d+)\s*g\s*fat", text.lower())
    if fat_match:
        nutrition["fat"] = int(fat_match.group(1))

    carbs_match = re.search(r"(\d+)\s*g\s*carbs", text.lower())
    if carbs_match:
        nutrition["carbs"] = int(carbs_match.group(1))

    sugar_match = re.search(r"(\d+)\s*g\s*sugar", text.lower())
    if sugar_match:
        nutrition["sugar"] = int(sugar_match.group(1))

    fiber_match = re.search(r"(\d+)\s*g\s*fiber", text.lower())
    if fiber_match:
        nutrition["fiber"] = int(fiber_match.group(1))

    sodium_match = re.search(r"(\d+)\s*mg\s*sodium", text.lower())
    if sodium_match:
        nutrition["sodium_mg"] = int(sodium_match.group(1))

    return nutrition

if __name__ == "__main__":
    sample_text = "625 kcal, 20g fat, 69g carbs, 3g fiber, 8g sugar, 36g protein, 892mg sodium"
    print(extract_nutrition(sample_text))