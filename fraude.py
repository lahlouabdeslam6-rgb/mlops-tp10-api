from functools import lru_cache
from pathlib import Path

import joblib
import pandas as pd
from pydantic import BaseModel, ConfigDict, Field

ROOT = Path(__file__).resolve().parent
FEATURES = ["montant", "anciennete", "freq_24h", "nuit"]
REFERENCE = {"montant": 1800, "anciennete": 30, "freq_24h": 4, "nuit": 1}
VERSION = "1.0.0"


class Transaction(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, allow_inf_nan=False)
    montant: float = Field(gt=0, le=1_000_000)
    anciennete: int = Field(ge=0, le=600)
    freq_24h: int = Field(ge=0, le=500)
    nuit: int = Field(ge=0, le=1)


class Prediction(BaseModel):
    fraude: bool
    probabilite: float = Field(ge=0, le=1)
    version_modele: str
    id_requete: str


@lru_cache(maxsize=1)
def load_model():
    model = joblib.load(ROOT / "models" / "model.pkl")
    if list(model.feature_names_in_) != FEATURES or list(model.classes_) != [0, 1]:
        raise ValueError("Le modèle local ne correspond pas au TP10.")
    return model


def score(model, values):
    frame = pd.DataFrame([values], columns=FEATURES)
    probability = float(model.predict_proba(frame)[0, 1])
    return {"fraude": probability > 0.5, "probabilite": round(probability, 4)}
