import os

import requests
from django.shortcuts import render
from django.views.decorators.http import require_http_methods
from pydantic import ValidationError

from fraude import REFERENCE, Prediction, Transaction
from .forms import TransactionForm
from .models import Verification


@require_http_methods(["GET", "POST"])
def verifier(request):
    form = TransactionForm(request.POST if request.method == "POST" else None, initial=REFERENCE)
    result = None
    error = ""
    if request.method == "POST" and form.is_valid():
        base = os.environ.get("API_URL", "http://127.0.0.1:8000").rstrip("/")
        try:
            transaction = Transaction.model_validate(form.cleaned_data)
            response = requests.post(base + "/v1/predict", json=transaction.model_dump(),
                                     headers={"X-API-Key": os.environ.get("API_KEY", "")},
                                     timeout=3, allow_redirects=False)
            response.raise_for_status()
            result = Prediction.model_validate(response.json())
        except (requests.RequestException, ValueError, ValidationError):
            error = "Service de prédiction indisponible. Réessayez plus tard."
        else:
            Verification.objects.get_or_create(id_requete=result.id_requete, defaults=result.model_dump(exclude={"id_requete"}))
    return render(request, "django.html", {"form": form, "result": result, "error": error})
