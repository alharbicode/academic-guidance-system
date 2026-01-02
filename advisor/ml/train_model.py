# advisor/ml/train_model.py
from pathlib import Path
import json
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import accuracy_score, f1_score, classification_report
import joblib

ARTIFACTS_DIR = Path(__file__).resolve().parent / "artifacts"
DATASET_PATH = ARTIFACTS_DIR / "dataset.csv"
MODEL_PATH = ARTIFACTS_DIR / "academic_advisor_model.joblib"
META_PATH = ARTIFACTS_DIR / "metadata.json"

def train(seed=42):
    df = pd.read_csv(DATASET_PATH)

    # الأعمدة (features) بترتيب ثابت
    feature_order = [c for c in df.columns if c not in ["label"]]
    X = df[feature_order]
    y = df["label"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=seed, stratify=y
    )

    model = DecisionTreeClassifier(
        random_state=seed,
        max_depth=6,
        min_samples_leaf=10
    )

    model.fit(X_train, y_train)

    pred = model.predict(X_test)
    acc = accuracy_score(y_test, pred)
    f1 = f1_score(y_test, pred, average="macro")

    print("✅ Accuracy:", round(acc, 4))
    print("✅ F1 (macro):", round(f1, 4))
    print(classification_report(y_test, pred))

    joblib.dump(model, MODEL_PATH)

    meta = {
        "feature_order": feature_order,
        "class_labels": list(model.classes_),
    }
    META_PATH.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"✅ Model saved: {MODEL_PATH}")
    print(f"✅ Meta saved : {META_PATH}")

if __name__ == "__main__":
    train()
