# TritonFuel

TritonFuel is a Python-based data and machine learning project that analyzes nutrition patterns in UC San Diego dining hall food. The current version focuses on 64 Degrees and builds an end-to-end pipeline that scrapes menu data, collects nutrition facts for individual dishes, constructs a structured dataset, and applies unsupervised learning to discover interpretable nutrition profiles.

## Project Goals

- Build an automated pipeline for collecting UCSD dining hall menu data
- Structure dish-level nutrition features into an analyzable dataset
- Apply machine learning to discover meaningful nutrition patterns
- Create a foundation for future recommendation, ranking, and full-stack product features

## Current Scope

This version focuses on **64 Degrees** and includes:
- Menu scraping across meal periods and stations
- Nutrition detail scraping for individual dishes
- Structured dataset generation
- KMeans clustering for nutrition profile discovery
- Cluster labeling and summary analysis

## Dataset

The pipeline currently produces a dataset for **292 dishes** from 64 Degrees.

### Core fields
- `dining_hall`
- `meal_period`
- `station`
- `category`
- `dish_name`
- `description`
- `calories`
- `price`
- `serving_size`
- `fat_g`
- `carbs_g`
- `fiber_g`
- `sugar_g`
- `protein_g`
- `sodium_mg`

## Machine Learning Component

The project uses **KMeans clustering** on nutrition features:
- calories
- fat
- carbs
- fiber
- sugar
- protein
- sodium

The current clustering analysis identifies four interpretable nutrition profiles:
- `light_sides`
- `heavy_high_protein_meals`
- `sugary_items`
- `balanced_entrees`

## Key Files

- `scrape_menu.py` — scrapes menu data from 64 Degrees
- `scrape_nutrition.py` — collects nutrition facts for scraped dishes
- `cluster_analysis.py` — runs KMeans clustering on nutrition features
- `cluster_summary.py` — labels clusters and summarizes cluster-level insights
- `data/64degrees_menu.csv` — scraped menu-level dataset
- `data/64degrees_full.csv` — full nutrition dataset
- `data/64degrees_clustered.csv` — clustered dataset
- `data/64degrees_clustered_labeled.csv` — clustered dataset with interpretable labels

## How to Run

Install dependencies:

```bash
pip3 install -r requirements.txt