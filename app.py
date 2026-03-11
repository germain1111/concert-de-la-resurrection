from flask import Flask, render_template, request, redirect, url_for, session
from pymongo import MongoClient
from datetime import datetime
import uuid

app = Flask(__name__)
app.secret_key = "concert_secret_key"

client = MongoClient("mongodb://localhost:27017/")
db = client["concert_db"]
collection = db["participants"]

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        session["user_data"] = {
            "id": str(uuid.uuid4()),
            "nom": request.form["nom"],
            "prenom": request.form["prenom"],
            "ville": request.form["ville"],
            "paroisse": request.form["paroisse"],
            "contact": request.form["contact"],
            "montant": request.form["montant"],
            "date": datetime.now()
        }
        return redirect(url_for("payment"))
    return render_template("index.html")

@app.route("/payment")
def payment():
    if "user_data" not in session:
        return redirect(url_for("index"))
    return render_template("payment.html")

@app.route("/confirm_payment", methods=["POST"])
def confirm_payment():
    if "user_data" in session:
        collection.insert_one(session["user_data"])
        session.pop("user_data", None)
        return render_template("success.html")
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(debug=True)