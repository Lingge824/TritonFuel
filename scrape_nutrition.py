import requests
from bs4 import BeautifulSoup
import pandas as pd
import re
import time
from urllib.parse import urljoin
MENU_FILE = "data/64degrees_menu.csv"
BASE_URL = "https://hdh-web.ucsd.edu/dining/apps/diningservices/"
HOME_URL = "https://hdh-web.ucsd.edu/dining/apps/diningservices/Restaurants/Venue_V3?locId=64&subLocNum=01&locDetID=35&dayNum=0"

def fetch_page(url):
    headers = {"User-Agent": "Mozilla/5.0"}
    response = requests.get(url, headers=headers, timeout=20)
    response.raise_for_status()
    return response.text

def find_nutrition_link_by_name(html, dish_name):
    soup = BeautifulSoup(html, "lxml")

    for a in soup.find_all("a", href=True):
        text = a.get_text(" ", strip=True)
        href = a["href"]

        if text == dish_name and "Nutritionfacts2" in href:
            return urljoin(BASE_URL, href)

    return None

def parse_nutrition_page(html):
    soup = BeautifulSoup(html, "lxml")
    text = soup.get_text("\n", strip=True)
    full_text = " | ".join([line.strip() for line in text.split("\n") if line.strip()])

    result = {
        "nutrition_url": None,
        "serving_size": None,
        "fat_g": None,
        "carbs_g": None,
        "fiber_g": None,
        "sugar_g": None,
        "protein_g": None,
        "sodium_mg": None
    }

    serving_match = re.search(r"Serving Size\s+([^\|]+?)(?=\s*\|\s*Amount per serving|\s*\|\s*Calories|$)", full_text, re.IGNORECASE)
    if serving_match:
        result["serving_size"] = serving_match.group(1).strip()

    fat_match = re.search(r"Total Fat\s+(\d+(?:\.\d+)?)\s*g", full_text, re.IGNORECASE)
    if fat_match:
        result["fat_g"] = float(fat_match.group(1))

    carbs_match = re.search(r"Tot\.\s*Carb\.\s*(\d+(?:\.\d+)?)\s*g", full_text, re.IGNORECASE)
    if carbs_match:
        result["carbs_g"] = float(carbs_match.group(1))

    fiber_match = re.search(r"Dietary Fiber\s+(\d+(?:\.\d+)?)\s*g", full_text, re.IGNORECASE)
    if fiber_match:
        result["fiber_g"] = float(fiber_match.group(1))

    sugar_match = re.search(r"Sugars\s+(\d+(?:\.\d+)?)\s*g", full_text, re.IGNORECASE)
    if sugar_match:
        result["sugar_g"] = float(sugar_match.group(1))

    protein_match = re.search(r"Protein\s+(\d+(?:\.\d+)?)\s*g", full_text, re.IGNORECASE)
    if protein_match:
        result["protein_g"] = float(protein_match.group(1))

    sodium_match = re.search(r"Sodium\s+(\d+(?:\.\d+)?)\s*mg", full_text, re.IGNORECASE)
    if sodium_match:
        result["sodium_mg"] = float(sodium_match.group(1))

    return result

if __name__ == "__main__":
    df = pd.read_csv(MENU_FILE)

    venue_html = fetch_page(HOME_URL)

    nutrition_rows = []

    for idx, row in df.iterrows():
        dish_name = row["dish_name"]
        print(f"[{idx+1}/{len(df.head(10))}] {dish_name}")

        nutrition_url = find_nutrition_link_by_name(venue_html, dish_name)

        row_result = {
            "nutrition_url": nutrition_url,
            "serving_size": None,
            "fat_g": None,
            "carbs_g": None,
            "fiber_g": None,
            "sugar_g": None,
            "protein_g": None,
            "sodium_mg": None
        }

        if nutrition_url:
            try:
                nutrition_html = fetch_page(nutrition_url)
                parsed = parse_nutrition_page(nutrition_html)
                row_result.update(parsed)
                row_result["nutrition_url"] = nutrition_url
            except Exception as e:
                print(f"  Failed: {e}")
        else:
            print("  No nutrition link found")

        nutrition_rows.append(row_result)
        time.sleep(0.3)

    nutrition_df = pd.DataFrame(nutrition_rows)
    full_df = pd.concat([df.reset_index(drop=True), nutrition_df], axis=1)
    print(full_df)
    full_df.to_csv("data/64degrees_full.csv", index=False)
    print("\nSaved to data/64degrees_full.csv")