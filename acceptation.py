"""Vérifie le rendu TP10 contre une instance locale de l'API."""
import json
import os
from pathlib import Path
from unittest.mock import patch

import django
import requests
from django.conf import settings
from django.core.management import call_command
from django.test import Client, override_settings
from dotenv import load_dotenv

from fraude import REFERENCE
from web_flask import app as flask

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "web_django.settings")
django.setup()
from web_django.models import Verification


def acceptance():
    path = os.environ.get("TP10_DB")
    if not path or Path(path).name == "db.sqlite3":
        raise RuntimeError("TP10_DB doit désigner une base de test distincte.")
    assert str(settings.DATABASES["default"]["NAME"]) == path
    call_command("migrate", verbosity=0)
    api = os.environ.get("API_URL", "http://127.0.0.1:8000")
    route = api.rstrip("/") + "/v1/predict"
    headers = {"X-API-Key": os.environ["API_KEY"]}
    reference = requests.post(route, json=REFERENCE, headers=headers, timeout=8)
    assert reference.status_code == 200 and reference.json()["probabilite"] == 0.8899
    statuses = {
        "absente": requests.post(route, json=REFERENCE, timeout=5).status_code,
        "montant_invalide": requests.post(route, json=REFERENCE | {"montant": -5},
                                          headers=headers, timeout=5).status_code,
    }
    assert statuses == {"absente": 401, "montant_invalide": 422}
    cors = {}
    for origin, code in (("http://127.0.0.1:8081", 200), ("http://localhost:8082", 200),
                         ("http://127.0.0.1:9999", 400)):
        response = requests.options(route, headers={
            "Origin": origin, "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "Content-Type,X-API-Key",
        }, timeout=5)
        assert response.status_code == code
        assert (response.headers.get("Access-Control-Allow-Origin") == origin) == (code == 200)
        cors[origin] = code

    flask_results = {}
    for version in ("v1", "v2"):
        with patch.dict(flask.config, TP10_FLASK_VARIANT=version), flask.test_client() as client:
            ok = client.post("/", data=REFERENCE)
            negative = client.post("/", data=REFERENCE | {"montant": -5})
            invalid_text = client.post("/", data=REFERENCE | {"montant": "abc"})
            assert "0.8899" in ok.text and "Fraude probable" in ok.text
            assert "Saisie invalide" in invalid_text.text
            assert ("Saisie invalide" in negative.text) == (version == "v2")
            flask_results[version] = {"reference": 0.8899, "montant_negatif_refuse": version == "v2"}

    with override_settings(ALLOWED_HOSTS=["testserver"]):
        client = Client(enforce_csrf_checks=True)
        assert client.get("/").status_code == 200
        form = {"csrfmiddlewaretoken": client.cookies["csrftoken"].value}
        before = Verification.objects.count()
        bad = client.post("/", REFERENCE | form | {"montant": -5})
        assert "errorlist" in bad.content.decode() and Verification.objects.count() == before
        django_results = []
        cases = [(REFERENCE, 0.8899), ({"montant": 250, "anciennete": 84, "freq_24h": 1, "nuit": 0}, 0.0),
                 ({"montant": 12000, "anciennete": 2, "freq_24h": 15, "nuit": 1}, 1.0)]
        for values, probability in cases:
            past = set(Verification.objects.values_list("id_requete", flat=True))
            answer = client.post("/", values | form)
            row = Verification.objects.exclude(id_requete__in=past).get()
            assert row.probabilite == probability and row.id_requete in answer.content.decode()
            django_results.append({"id_requete": row.id_requete, "probabilite": row.probabilite})
        with patch("web_django.views.requests.post", side_effect=requests.ConnectionError):
            offline = client.post("/", REFERENCE | form)
        assert "Service de prédiction indisponible" in offline.content.decode()
        assert Verification.objects.count() == before + 3
        assert client.get("/admin/").status_code == 302

    return {"api": reference.json(), "statuts_http": statuses, "cors": cors, "flask": flask_results,
            "django": django_results, "historique_apres_echecs": "inchangé", "admin_protege": True}


if __name__ == "__main__":
    print(json.dumps(acceptance(), ensure_ascii=False, indent=2))
