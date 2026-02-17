import pandas as pd
import pickle
from sklearn.preprocessing import LabelEncoder, StandardScaler

def preprocess(input_path, output_path, scaler_path=None):
    df = pd.read_csv(input_path)
    
    # Standardize column names: strip whitespace and convert to lowercase for matching
    df.columns = df.columns.str.strip()
    
    # Print available columns for debugging
    print(f"Available columns: {df.columns.tolist()}")
    
    # Check for required columns (case-insensitive)
    required_cols = ["Age", "Annual Income", "Spending Score", "Gender", "Purchased"]
    for col in required_cols:
        if col not in df.columns:
            raise ValueError(f"Missing required column: '{col}'. Available columns: {df.columns.tolist()}")
    
    df.dropna(inplace=True)

    # Encode Gender
    df["Gender"] = LabelEncoder().fit_transform(df["Gender"])

    # Scale numeric columns and save the scaler
    scaler = StandardScaler()
    cols = ["Age", "Annual Income", "Spending Score"]
    df[cols] = scaler.fit_transform(df[cols])

    # Save the scaler for later use in prediction
    if scaler_path is None:
        scaler_path = "models/scaler.pkl"
    
    with open(scaler_path, "wb") as f:
        pickle.dump(scaler, f)
    
    print(f"Scaler saved to {scaler_path}")

    df.to_csv(output_path, index=False)
    return df
