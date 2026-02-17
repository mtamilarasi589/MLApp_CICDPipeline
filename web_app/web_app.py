from flask import Flask, render_template, request, redirect, session
import requests

app = Flask(__name__)
app.secret_key = "web_secret"

ML_API = "http://localhost:5001"

USERS = {
    "admin": {"password": "admin123", "role": "admin"},
    "client": {"password": "client123", "role": "client"}
}

@app.route("/")
def login():
    return render_template("login.html")

@app.route("/login", methods=["POST"])
def do_login():
    user = USERS.get(request.form["username"])
    if user and user["password"] == request.form["password"]:
        session["role"] = user["role"]
        return redirect("/admin" if user["role"] == "admin" else "/client")
    return "Invalid login"

@app.route("/admin")
def admin():
    if session.get("role") != "admin":
        return redirect("/")
    return render_template("admin_dashboard.html")

@app.route("/client")
def client():
    if session.get("role") != "client":
        return redirect("/")
    return render_template("client_dashboard.html")

@app.route("/upload", methods=["POST"])
def upload():
    # Check if user is authorized
    if session.get("role") != "admin":
        return {"message": "Unauthorized access"}, 403
    
    if "dataset" not in request.files:
        return {"message": "No file part in the request"}, 400

    file = request.files["dataset"]
    
    # Check if file has a valid filename
    if file.filename == "":
        return {"message": "No file selected"}, 400
    
    try:
        r = requests.post(f"{ML_API}/train", files={"dataset": file})
        return r.json()
    except requests.exceptions.RequestException as e:
        return {"message": f"Error training model: {str(e)}"}, 500

@app.route("/predict", methods=["POST"])
def predict():
    if session.get("role") != "client":
        return {"message": "Unauthorized access"}, 403
    
    try:
        return requests.post(f"{ML_API}/predict", json=request.json).json()
    except requests.exceptions.RequestException as e:
        return {"message": f"Error making prediction: {str(e)}"}, 500

@app.route("/client-analytics")
def analytics():
    if session.get("role") != "client":
        return {"message": "Unauthorized access"}, 403
    
    try:
        return requests.get(f"{ML_API}/analytics").json()
    except requests.exceptions.RequestException as e:
        return {"message": f"Error fetching analytics: {str(e)}"}, 500

app.run(port=5000, debug=True)
