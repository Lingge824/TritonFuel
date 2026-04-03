import pandas as pd

DATA_FILE = "data/64degrees_clustered.csv"

CLUSTER_NAME_MAP = {
    0: "light_sides",
    1: "heavy_high_protein_meals",
    2: "sugary_items",
    3: "balanced_entrees"
}

FEATURE_COLUMNS = [
    "calories",
    "fat_g",
    "carbs_g",
    "fiber_g",
    "sugar_g",
    "protein_g",
    "sodium_mg"
]

def load_data(file_path):
    df = pd.read_csv(file_path)
    df["cluster_name"] = df["cluster"].map(CLUSTER_NAME_MAP)
    return df

if __name__ == "__main__":
    df = load_data(DATA_FILE)

    print("Cluster counts:")
    print(df["cluster_name"].value_counts())
    
    print("\nAverage nutrition values by cluster:")
    cluster_means = df.groupby("cluster_name")[FEATURE_COLUMNS].mean().round(2)
    print(cluster_means)

    print("\nSample dishes from each cluster:")
    for cluster_id, cluster_name in CLUSTER_NAME_MAP.items():
        print(f"\n=== {cluster_name} ===")
        sample = df[df["cluster"] == cluster_id][
            ["dish_name", "meal_period", "station", "calories", "protein_g", "sugar_g"]
        ].head(10)
        print(sample)

    print("\nCluster distribution by station:")
    station_cluster = pd.crosstab(df["station"], df["cluster_name"])
    print(station_cluster)

    df.to_csv("data/64degrees_clustered_labeled.csv", index=False)
    print("\nSaved to data/64degrees_clustered_labeled.csv")