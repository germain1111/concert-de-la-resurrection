import os
from flask import Flask, render_template, request, redirect, url_for, session
from pymongo import MongoClient
from datetime import datetime
import uuid

# =========================
# Configuration Flask
# =========================
app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "concert_secret_key")  # clé secrète sécurisée via Render

# =========================
# Connexion MongoDB
# =========================
mongodb_uri = os.getenv("MONGODB_URI")  # récupère l'URI depuis Render
if not mongodb_uri:
    raise ValueError("Veuillez définir la variable d'environnement MONGODB_URI dans Render")

client = MongoClient(mongodb_uri)
db = client["concert_db"]
collection = db["participants"]

# =========================
# Routes
# =========================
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


# =========================
# Lancement de l'application
# =========================
if __name__ == "__main__":
    # Sur Render, le port est fourni via la variable d'environnement PORT
    port = int(os.getenv("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)