# advisor/ai/nlp.py
import re

KEYWORDS_MAP = {
    # حاسوب/برمجة
    "like_programming": ["برمجة", "كود", "python", "جافا", "تطوير", "تطبيق", "موقع", "سوفتوير"],
    "like_networks": ["شبكات", "راوتر", "سيسكو", "سيرفر", "شبكة", "بروتوكول"],
    "like_cyber": ["أمن", "اختراق", "سيبراني", "hacking", "penetration", "forensics"],

    # صحي
    "like_biology": ["أحياء", "تشريح", "جسم", "biology"],
    "likes_hospital_env": ["مستشفى", "عيادة", "مرضى", "تمريض"],
    "dislikes_blood": ["أخاف من الدم", "أكره الدم", "ما احب الدم", "دم"],

    # هندسة/رياضيات
    "like_math": ["رياضيات", "حساب", "معادلات", "فيزياء", "math", "physics"],
    "problem_solving": ["حل المشاكل", "تحليل", "تفكير", "منطق", "problem"],

    # إداري/تواصل
    "communication": ["تواصل", "إقناع", "حديث", "تقديم", "عرض"],
    "leadership": ["قيادة", "إدارة فريق", "مسؤول", "تنظيم"],
    "like_business": ["تجارة", "إدارة", "محاسبة", "اقتصاد", "تسويق"],

    # تصميم
    "like_design": ["تصميم", "رسم", "فوتوشوب", "جرافيك", "ui", "ux"],
}

def extract_features_from_text(text: str) -> dict:
    """
    يرجع dict features = {feature_key: 0/1}
    """
    text = (text or "").strip()
    if not text:
        return {}

    lowered = text.lower()
    features = {}

    for feat, words in KEYWORDS_MAP.items():
        hit = False
        for w in words:
            # بحث بسيط (ممكن توسع لاحقًا)
            if re.search(re.escape(w.lower()), lowered):
                hit = True
                break
        if hit:
            # dislikes_blood تعتبر "1" = يوجد نفور من الدم
            features[feat] = 1

    return features
