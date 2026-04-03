import pandas as pd
from sklearn.tree import DecisionTreeClassifier
import joblib

def train_classifier(data_path="data/menu_processed.csv"):
    df = pd.read_csv(data_path)

    X = df[["calories", "protein", "fat", "carbs", "sugar"]]
    y = df["fitness_category"]

    model = DecisionTreeClassifier(random_state=42)
    model.fit(X, y)

    joblib.dump(model, "models/food_classifier.pkl")
    return model

def predict_category(model, calories, protein, fat, carbs, sugar):
    X_new = [[calories, protein, fat, carbs, sugar]]
    return model.predict(X_new)[0]

if __name__ == "__main__":
    model = train_classifier()
    pred = predict_category(model, 300, 30, 8, 10, 2)
    print(pred)