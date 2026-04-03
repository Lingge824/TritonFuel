import requests
from bs4 import BeautifulSoup
import pandas as pd
import re

URL_64 = "https://hdh-web.ucsd.edu/dining/apps/diningservices/Restaurants/Venue_V3?locId=64&subLocNum=01&locDetID=35&dayNum=0"

MEAL_LABELS = [
    "Breakfast Menu",
    "Lunch Menu",
    "Dinner Menu",
    "Brunch Menu",
    "Late Night Menu"
]

STATION_NAMES = [
    "Taqueria",
    "Triton Grill",
    "Wok",
    "Garden Bar",
    "Al Dente",
    "Umi"
]

SECTION_HEADERS = {"Base", "Beverages", "Bowls", "Desserts", "Sides"}

def fetch_page(url):
    headers = {"User-Agent": "Mozilla/5.0"}
    response = requests.get(url, headers=headers, timeout=20)
    response.raise_for_status()
    return response.text

def get_text_lines(html):
    soup = BeautifulSoup(html, "lxml")
    text = soup.get_text("\n", strip=True)
    lines = [line.strip() for line in text.split("\n") if line.strip()]
    return lines

def find_meal_start(lines, meal_label):
    for i, line in enumerate(lines):
        if line == meal_label:
            return i
    return None

def find_meal_end(lines, start_idx):
    for i in range(start_idx + 1, len(lines)):
        if lines[i] in MEAL_LABELS:
            return i
    return len(lines)

def extract_station_block_within_meal(meal_lines, station_name):
    start_station = None
    for i, line in enumerate(meal_lines):
        if line == station_name:
            start_station = i
            break

    if start_station is None:
        return []

    block = []
    for i in range(start_station + 1, len(meal_lines)):
        line = meal_lines[i]

        if line in STATION_NAMES:
            break

        block.append(line)

    return block

def parse_station_block(block):
    records = []
    i = 0
    current_category = None

    while i < len(block):
        line = block[i]

        if line in SECTION_HEADERS:
            current_category = line
            i += 1
            continue

        if i + 3 < len(block):
            dish_name = block[i]
            description = block[i + 1]
            cal_line = block[i + 2]
            price_line = block[i + 3]

            cal_match = re.match(r"(\d+)\s+Cals", cal_line)
            price_match = re.match(r"\$(\d+(?:\.\d+)?)", price_line)

            if cal_match and price_match:
                records.append({
                    "category": current_category,
                    "dish_name": dish_name,
                    "description": description,
                    "calories": int(cal_match.group(1)),
                    "price": float(price_match.group(1))
                })
                i += 4
                continue

        i += 1

    return records

def deduplicate_records(records):
    seen = set()
    unique_records = []

    for record in records:
        key = (
            record["meal_period"],
            record["station"],
            record["dish_name"]
        )
        if key in seen:
            continue
        seen.add(key)
        unique_records.append(record)

    return unique_records

if __name__ == "__main__":
    html = fetch_page(URL_64)
    lines = get_text_lines(html)

    all_records = []

    for meal_label in MEAL_LABELS:
        meal_start = find_meal_start(lines, meal_label)
        if meal_start is None:
            continue

        meal_end = find_meal_end(lines, meal_start)
        meal_lines = lines[meal_start:meal_end]

        for station_name in STATION_NAMES:
            station_block = extract_station_block_within_meal(meal_lines, station_name)
            if not station_block:
                continue

            station_records = parse_station_block(station_block)

            for record in station_records:
                record["dining_hall"] = "64 Degrees"
                record["meal_period"] = meal_label.replace(" Menu", "")
                record["station"] = station_name

            all_records.extend(station_records)

    all_records = deduplicate_records(all_records)

    df = pd.DataFrame(all_records)

    if not df.empty:
        df = df[
            [
                "dining_hall",
                "meal_period",
                "station",
                "category",
                "dish_name",
                "description",
                "calories",
                "price"
            ]
        ].sort_values(by=["meal_period", "station", "category", "dish_name"])

    print(df)
    print(f"\nTotal dishes scraped: {len(df)}")

    df.to_csv("data/64degrees_menu.csv", index=False)
    print("\nSaved to data/64degrees_menu.csv")