from flask import Flask, request, jsonify
import pickle, pandas as pd
import numpy as np
from preprocessing import preprocess
from train import train_model

app = Flask(__name__)
MODEL_PATH = "models/decision_tree.pkl"
SCALER_PATH = "models/scaler.pkl"

def load_model():
    return pickle.load(open(MODEL_PATH, "rb"))

def load_scaler():
    try:
        return pickle.load(open(SCALER_PATH, "rb"))
    except FileNotFoundError:
        raise FileNotFoundError("Scaler not found. Please train the model first.")

@app.route("/train", methods=["POST"])
def train():
    if "dataset" not in request.files:
        return {"message": "No file received"}, 400

    file = request.files["dataset"]

    raw = "data/raw/uploaded.csv"
    processed = "data/processed/clean.csv"

    try:
        file.save(raw)
        preprocess(raw, processed)
        msg = train_model()
        return jsonify({"message": msg})
    except ValueError as e:
        return jsonify({"message": f"Data validation error: {str(e)}"}), 400
    except Exception as e:
        return jsonify({"message": f"Error training model: {str(e)}"}), 500

@app.route("/predict", methods=["POST"])
def predict():
    try:
        model = load_model()
        scaler = load_scaler()
        data = request.get_json()
        
        if not data or not all(k in data for k in ["age", "income", "score"]):
            return jsonify({"message": "Missing required fields: age, income, score"}), 400

        # Get raw input values
        raw_values = np.array([[data["age"], data["income"], data["score"]]])
        
        # Scale the input data using the same scaler as training
        scaled_values = scaler.transform(raw_values)
        
        # Make prediction on scaled data
        pred = model.predict(scaled_values)
        return jsonify({"prediction": int(pred[0])})
    except FileNotFoundError as e:
        return jsonify({"message": str(e)}), 400
    except Exception as e:
        return jsonify({"message": f"Prediction error: {str(e)}"}), 500

@app.route("/analytics")
def analytics():
    try:
        df = pd.read_csv("data/processed/clean.csv")
        return jsonify({
            "total": len(df),
            "buyers": int(df["Purchased"].sum()),
            "non_buyers": int(len(df) - df["Purchased"].sum())
        })
    except FileNotFoundError:
        return jsonify({"message": "No processed data available. Please train a model first."}), 400
    except Exception as e:
        return jsonify({"message": f"Analytics error: {str(e)}"}), 500

app.run(port=5001, debug=True)
