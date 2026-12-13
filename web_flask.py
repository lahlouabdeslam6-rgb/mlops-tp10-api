import math
import os

from flask import Flask, render_template, request
from pydantic import ValidationError

from fraude import REFERENCE, Transaction, load_model, score

app = Flask(__name__)
app.config["TP10_FLASK_VARIANT"] = os.getenv("TP10_FLASK_VARIANT", "v2")


@app.route("/", methods=["GET", "POST"])
def verifier():
    values = REFERENCE.copy()
    result = None
    error = ""
    if request.method == "POST":
        values = {name: request.form.get(name, "") for name in REFERENCE}
        try:
            inputs = {
                "montant": float(values["montant"]),
                "anciennete": int(values["anciennete"]),
                "freq_24h": int(values["freq_24h"]),
                "nuit": int(values["nuit"]),
            }
            if not math.isfinite(inputs["montant"]):
                raise ValueError("montant non fini")
            if app.config["TP10_FLASK_VARIANT"] == "v2":
                inputs = Transaction.model_validate(inputs).model_dump()
        except (ValueError, ValidationError):
            error = "Saisie invalide. Vérifiez les types et les bornes."
        else:
            result = score(load_model(), inputs)
    return render_template("flask.html", values=values, result=result, error=error,
                           version=app.config["TP10_FLASK_VARIANT"])
