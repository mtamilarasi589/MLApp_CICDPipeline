import pandas as pd
import pickle
from sklearn.tree import DecisionTreeClassifier

def train_model():
    df = pd.read_csv("data/processed/clean.csv")
    
    # Verify required columns exist
    required_cols = ["Age", "Annual Income", "Spending Score", "Purchased"]
    for col in required_cols:
        if col not in df.columns:
            raise ValueError(f"Missing required column: '{col}'. Available columns: {df.columns.tolist()}")

    X = df[["Age", "Annual Income", "Spending Score"]]
    y = df["Purchased"]

    model = DecisionTreeClassifier(max_depth=5)
    model.fit(X, y)

    with open("models/decision_tree.pkl", "wb") as f:
        pickle.dump(model, f)

    return "Model trained successfully"
