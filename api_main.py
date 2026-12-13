import logging
import os
import secrets
from collections import deque
from contextlib import asynccontextmanager
from threading import Lock
from time import monotonic, perf_counter
from typing import Annotated
from uuid import uuid4

from fastapi import Depends, FastAPI, HTTPException, Request, Security
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import APIKeyHeader

from fraude import FEATURES, VERSION, Prediction, Transaction, load_model, score

LOG = logging.getLogger("uvicorn.error")
key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


def create_app():
    origins = os.environ.get(
        "ORIGINES_WEB", "http://127.0.0.1:8081,http://localhost:8081,http://localhost:8082"
    )
    calls = deque()
    lock = Lock()

    @asynccontextmanager
    async def lifespan(app):
        key = os.environ.get("API_KEY", "")
        if len(key) < 32 or not key.isascii():
            raise RuntimeError("API_KEY doit contenir au moins 32 caractères ASCII.")
        app.state.key = key.encode("ascii")
        app.state.model = load_model()
        yield

    app = FastAPI(title="TP10 | Analyse de transactions", version=VERSION, lifespan=lifespan)
    app.add_middleware(CORSMiddleware,
                       allow_origins=[value.strip() for value in origins.split(",") if value.strip()],
                       allow_methods=["POST", "GET"], allow_headers=["X-API-Key", "Content-Type"])

    def authorize(request: Request, supplied: Annotated[str | None, Security(key_header)]):
        with lock:
            now = monotonic()
            while calls and now - calls[0] >= 60:
                calls.popleft()
            if len(calls) >= 60:
                raise HTTPException(429, "Limite de débit atteinte.", headers={"Retry-After": "60"})
            calls.append(now)
        if not supplied or not secrets.compare_digest(supplied.encode("utf-8"), request.app.state.key):
            raise HTTPException(401, "Clé d’API absente ou invalide.")

    @app.get("/health")
    def health():
        return {"statut": "ok", "modele_charge": True}

    @app.get("/v1/model-info", dependencies=[Depends(authorize)])
    def model_info():
        return {"version_modele": VERSION, "variables": FEATURES}

    @app.post("/v1/predict", response_model=Prediction, dependencies=[Depends(authorize)])
    def predict(transaction: Transaction, request: Request):
        started = perf_counter()
        result = score(request.app.state.model, transaction.model_dump())
        rid = uuid4().hex[:8]
        LOG.info("prediction id=%s version=%s duree_ms=%.1f", rid, VERSION, (perf_counter()-started)*1000)
        return Prediction(**result, version_modele=VERSION, id_requete=rid)

    return app


app = create_app()
