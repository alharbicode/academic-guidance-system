# advisor/ai/model_loader.py
import json
from pathlib import Path
import joblib

BASE_DIR = Path(__file__).resolve().parent.parent  # advisor/
ARTIFACTS_DIR = BASE_DIR / "ml" / "artifacts"

MODEL_PATH = ARTIFACTS_DIR / "academic_advisor_model.joblib"
META_PATH = ARTIFACTS_DIR / "metadata.json"

def load_artifacts():
    model = joblib.load(MODEL_PATH)
    meta = json.loads(META_PATH.read_text(encoding="utf-8"))
    return model, meta
