import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans

DATA_FILE = "data/64degrees_full.csv"

FEATURE_COLUMNS = [
    "calories",
    "fat_g",
    "carbs_g",
    "fiber_g",
    "sugar_g",
    "protein_g",
    "sodium_mg"
]

def load_and_prepare_data(file_path):
    df = pd.read_csv(file_path)

    # 只保留特征完整的行
    df_model = df.dropna(subset=FEATURE_COLUMNS).copy()

    X = df_model[FEATURE_COLUMNS]

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    return df_model, X_scaled, scaler

def run_kmeans(X_scaled, n_clusters=4):
    model = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    cluster_labels = model.fit_predict(X_scaled)
    return model, cluster_labels

def summarize_clusters(df_model, feature_columns):
    summary = df_model.groupby("cluster")[feature_columns].mean().round(2)
    return summary

if __name__ == "__main__":
    df_model, X_scaled, scaler = load_and_prepare_data(DATA_FILE)

    model, cluster_labels = run_kmeans(X_scaled, n_clusters=4)
    df_model["cluster"] = cluster_labels

    print("Cluster size:")
    print(df_model["cluster"].value_counts().sort_index())

    print("\nCluster feature means:")
    print(summarize_clusters(df_model, FEATURE_COLUMNS))

    print("\nSample dishes from each cluster:")
    for cluster_id in sorted(df_model["cluster"].unique()):
        print(f"\nCluster {cluster_id}:")
        sample = df_model[df_model["cluster"] == cluster_id][
            ["dish_name", "meal_period", "station", "calories", "protein_g", "sugar_g"]
        ].head(10)
        print(sample)

    df_model.to_csv("data/64degrees_clustered.csv", index=False)
    print("\nSaved to data/64degrees_clustered.csv")