from majors.models import Major
from advisor.models import QuestionBank
import random

# ربط feature_key بمجال (تقدر توسع القائمة لاحقًا)
# قواعد لكل سؤال: لأي مجال؟ وكم وزنه؟ وهل "نعم" تزيد أو تنقص؟
FEATURE_RULES = {
    # ===== Health (الصحي) =====
    "like_biology":         {"cat": "health", "yes": +3, "no": 0},
    "like_chemistry":       {"cat": "health", "yes": +2, "no": 0},
    "like_hospital":        {"cat": "health", "yes": +3, "no": 0},
    "like_help_people":     {"cat": "health", "yes": +3, "no": 0},
    "comfortable_shift":    {"cat": "health", "yes": +2, "no": 0},
    "patient_contact":      {"cat": "health", "yes": +3, "no": 0},
    "fear_blood":           {"cat": "health", "yes": -4, "no": +2},  # عكسي
    "like_lab_work":        {"cat": "health", "yes": +2, "no": 0},

    # ===== CS / Cyber (الحاسوب) =====
    "like_programming":     {"cat": "cs", "yes": +4, "no": 0},
    "enjoy_debugging":      {"cat": "cs", "yes": +3, "no": 0},
    "like_problem_solving": {"cat": "cs", "yes": +3, "no": 0},
    "like_computers":       {"cat": "cs", "yes": +2, "no": 0},
    "like_cybersecurity":   {"cat": "cs", "yes": +4, "no": 0},
    "like_networks":        {"cat": "cs", "yes": +3, "no": 0},
    "like_data":            {"cat": "cs", "yes": +3, "no": 0},
    "like_ai":              {"cat": "cs", "yes": +3, "no": 0},
    "like_gaming":          {"cat": "cs", "yes": +1, "no": 0},

    # ===== Engineering (الهندسي) =====
    "like_math":            {"cat": "engineering", "yes": +4, "no": 0},
    "like_physics":         {"cat": "engineering", "yes": +4, "no": 0},
    "like_building":        {"cat": "engineering", "yes": +3, "no": 0},
    "like_machines":        {"cat": "engineering", "yes": +3, "no": 0},
    "like_design_systems":  {"cat": "engineering", "yes": +3, "no": 0},
    "like_electronics":     {"cat": "engineering", "yes": +3, "no": 0},
    "like_projects":        {"cat": "engineering", "yes": +2, "no": 0},
    "like_workshop":        {"cat": "engineering", "yes": +2, "no": 0},

    # ===== Admin / Business (الإداري) =====
    "like_management":      {"cat": "admin", "yes": +4, "no": 0},
    "like_accounting":      {"cat": "admin", "yes": +4, "no": 0},
    "like_marketing":       {"cat": "admin", "yes": +3, "no": 0},
    "like_business":        {"cat": "admin", "yes": +3, "no": 0},
    "like_organization":    {"cat": "admin", "yes": +3, "no": 0},
    "like_leadership":      {"cat": "admin", "yes": +3, "no": 0},
    "like_numbers":         {"cat": "admin", "yes": +2, "no": 0},
    "like_sales":           {"cat": "admin", "yes": +2, "no": 0},

    # ===== Media / Design (الإعلام والتصميم) =====
    "like_design":          {"cat": "media", "yes": +4, "no": 0},
    "like_drawing":         {"cat": "media", "yes": +3, "no": 0},
    "like_content":         {"cat": "media", "yes": +3, "no": 0},
    "like_media":           {"cat": "media", "yes": +3, "no": 0},
    "like_photography":     {"cat": "media", "yes": +2, "no": 0},
    "like_video":           {"cat": "media", "yes": +2, "no": 0},
    "like_writing":         {"cat": "media", "yes": +2, "no": 0},
}


CATEGORIES = ["health", "engineering", "cs", "admin", "media", "other"]

CATEGORY_LABELS = {
    "health": "الصحي",
    "engineering": "الهندسي",
    "cs": "الحاسوب وتقنية المعلومات",
    "admin": "الإداري",
    "media": "الإعلام والتصميم",
    "other": "أخرى",
}

def gpa_rule(gpa: float):
    """
    لا ننهي من المعدل.
    المعدل يُستخدم فقط لاحقًا لرفع الثقة/الترجيح.
    """
    return None



import random

def pick_next_question(session, selected_category: str):
    answered_ids = session.answers.values_list("question_id", flat=True)

    scores = compute_scores(session, selected_category)
    top_cat = sorted(scores.items(), key=lambda x: x[1], reverse=True)[0][0]

    preferred_keys = [k for k, r in FEATURE_RULES.items() if r["cat"] == top_cat]

    preferred_qs = (QuestionBank.objects
        .filter(is_active=True)
        .exclude(id__in=answered_ids)
        .filter(feature_key__in=preferred_keys)
        .order_by("order", "id"))

    # ✅ اختر عشوائيًا من أول 5 أسئلة مناسبة (تنويع)
    preferred_list = list(preferred_qs[:5])
    if preferred_list:
        return random.choice(preferred_list)

    # fallback: أي سؤال غير مجاب
    any_qs = (QuestionBank.objects
        .filter(is_active=True)
        .exclude(id__in=answered_ids)
        .order_by("order", "id"))

    any_list = list(any_qs[:8])
    if any_list:
        return random.choice(any_list)

    return None



def update_features(session, question, answer_value):
    """
    تحويل الإجابة إلى Features داخل features_json.
    - bool: نعم=1 لا=0
    - choice: نخزن النص
    - number: نخزن رقم
    - text: نخزن نص
    """
    feats = session.features_json or {}
    key = question.feature_key

    if question.question_type == "bool":
        feats[key] = 1 if answer_value in ["yes", "1", "true", "نعم"] else 0
    elif question.question_type == "number":
        try:
            feats[key] = float(answer_value)
        except:
            feats[key] = 0
    else:
        feats[key] = str(answer_value).strip()

    session.features_json = feats
    session.last_question = question
    session.save(update_fields=["features_json", "last_question", "updated_at"])


def compute_scores(session, selected_category: str):
    scores = {c: 0 for c in CATEGORIES}
    feats = session.features_json or {}

    for feat_key, val in feats.items():
        rule = FEATURE_RULES.get(feat_key)
        if not rule:
            continue

        cat = rule["cat"]
        # نتعامل فقط مع bool المخزّن 1/0
        if isinstance(val, (int, float)):
            if val == 1:
                scores[cat] += rule.get("yes", 0)
            else:
                scores[cat] += rule.get("no", 0)

    # Bonus بسيط لاختيار الطالب للكلية
    if selected_category in scores:
        scores[selected_category] += 1

    # Bonus بسيط للمعدل (ترجيح فقط وليس قرار)
    gpa = float(session.gpa or 0)
    if gpa >= 85:
        scores["health"] += 1
    elif gpa >= 75:
        scores["engineering"] += 1
        scores["cs"] += 1
    elif gpa >= 60:
        scores["admin"] += 1

    return scores



def finalize_recommendation(session, selected_category: str):
    scores = compute_scores(session, selected_category)
    # ترتيب المجالات
    top_categories = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    top_cat = top_categories[0][0]

    # نختار Major من DB حسب category (لو موجود)
    major = Major.objects.filter(category=top_cat).order_by("name").first()

    # نسبة ثقة بسيطة من مجموع النقاط
      # نسبة ثقة: تبدأ من 55% وتزيد حسب النقاط + GPA
    max_score = max(scores.values()) if scores else 0

    base = 0.55
    score_boost = min(max_score, 10) * 0.03   # +0.00 إلى +0.30
    gpa_boost = min(max(session.gpa or 0, 0), 100) / 100 * 0.10  # +0.00 إلى +0.10

    confidence = base + score_boost + gpa_boost
    confidence = min(confidence, 0.92)

    top3_labeled = [(CATEGORY_LABELS.get(k, k), v) for k, v in top_categories[:3]]
    return major, confidence, top3_labeled
