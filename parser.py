import re
def extract_nutrition(text):
    nutrition={}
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
    return nutrition

if __name__ == "__main__":
    sample_text = "250 kcal, 25g protein, 5g fat, 20g carbs, 3g sugar"
    print(extract_nutrition(sample_text))