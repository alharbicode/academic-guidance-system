# advisor/ai/engine.py
from .features import FEATURES
from .model_loader import load_artifacts

def _vectorize(features_json: dict, feature_order: list[str]) -> list[float]:
    vec = []
    for k in feature_order:
        v = features_json.get(k, None)
        # None = غير معروف → 0 (نقدر نخليه -1 لاحقاً)
        if v is None:
            vec.append(0.0)
        else:
            vec.append(float(v))
    return vec

def predict_major(features_json: dict):
    """
    يرجع: (major_key, confidence, proba_dict)
    """
    model, meta = load_artifacts()
    feature_order = meta["feature_order"]
    class_labels = meta["class_labels"]  # keys

    x = [_vectorize(features_json, feature_order)]
    proba = model.predict_proba(x)[0]
    best_idx = int(proba.argmax())
    best_key = class_labels[best_idx]
    confidence = float(proba[best_idx])

    proba_dict = {class_labels[i]: float(proba[i]) for i in range(len(class_labels))}
    return best_key, confidence, proba_dict

def choose_next_question_key(features_json: dict, asked_feature_keys: set[str], importance: dict | None = None):
    """
    نختار feature غير مجاب عليها ولم تُسأل بعد.
    - الأفضل: حسب feature_importances_ من الشجرة
    """
    # لو توفر importance (key -> importance) نرتّب
    remaining = [f for f in FEATURES if f not in asked_feature_keys and f not in features_json]
    if not remaining:
        return None

    if importance:
        remaining.sort(key=lambda k: importance.get(k, 0.0), reverse=True)

    return remaining[0]

def get_feature_importance_map():
    model, meta = load_artifacts()
    feature_order = meta["feature_order"]
    importances = getattr(model, "feature_importances_", None)
    if importances is None:
        return {}
    return {feature_order[i]: float(importances[i]) for i in range(len(feature_order))}
