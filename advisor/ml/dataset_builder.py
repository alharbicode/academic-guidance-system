# advisor/ml/dataset_builder.py
from pathlib import Path
import random
import pandas as pd
from advisor.ai.features import FEATURES

ARTIFACTS_DIR = Path(__file__).resolve().parent / "artifacts"
DATASET_PATH = ARTIFACTS_DIR / "dataset.csv"

MAJORS = [
    "MEDICINE",
    "DENTISTRY_PHARMACY",
    "ENGINEERING",
    "CYBER_CS",
    "BUSINESS_ADMIN",
    "DESIGN_MEDIA",
]

def _sample_features_for_major(major: str) -> dict:
    """
    قواعد توليد واقعية تقريبية (للتدريب الأكاديمي).
    1 = نعم/موجود، 0 = لا.
    """
    f = {k: 0 for k in FEATURES}

    if major == "MEDICINE":
        f["like_biology"] = 1
        f["likes_hospital_env"] = 1
        f["dislikes_blood"] = 0
        f["communication"] = random.choice([0, 1])
    elif major == "DENTISTRY_PHARMACY":
        f["like_biology"] = 1
        f["like_chemistry"] = 1
        f["communication"] = 1
    elif major == "ENGINEERING":
        f["like_math"] = 1
        f["problem_solving"] = 1
        f["leadership"] = random.choice([0, 1])
    elif major == "CYBER_CS":
        f["like_programming"] = 1
        f["like_networks"] = 1
        f["like_cyber"] = 1
        f["problem_solving"] = 1
    elif major == "BUSINESS_ADMIN":
        f["like_business"] = 1
        f["communication"] = 1
        f["leadership"] = 1
    elif major == "DESIGN_MEDIA":
        f["like_design"] = 1
        f["communication"] = random.choice([0, 1])

    # ضوضاء بسيطة (حتى ما يصير حفظ)
    for k in FEATURES:
        if random.random() < 0.08:
            f[k] = 1 - f[k]

    return f

def build_dataset(rows_per_major=400, seed=42):
    random.seed(seed)
    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)

    rows = []
    for major in MAJORS:
        for _ in range(rows_per_major):
            feats = _sample_features_for_major(major)
            # GPA تقريبية تساعد كمعلومة إضافية (اختياري)
            if major == "MEDICINE":
                gpa = random.uniform(80, 99)
            elif major == "DENTISTRY_PHARMACY":
                gpa = random.uniform(75, 89)
            elif major == "ENGINEERING":
                gpa = random.uniform(70, 88)
            elif major == "CYBER_CS":
                gpa = random.uniform(65, 90)
            elif major == "BUSINESS_ADMIN":
                gpa = random.uniform(60, 85)
            else:
                gpa = random.uniform(60, 90)

            row = {"gpa": round(gpa, 2), "label": major}
            row.update(feats)
            rows.append(row)

    df = pd.DataFrame(rows)
    df.to_csv(DATASET_PATH, index=False, encoding="utf-8")
    print(f"✅ Dataset saved: {DATASET_PATH} | rows={len(df)}")

if __name__ == "__main__":
    build_dataset()
