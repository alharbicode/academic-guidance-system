# advisor/ai/rules.py

def gpa_rule_gate(gpa: float | None):
    """
    يرجع:
      - (major_key, confidence) إذا قرار مباشر
      - (None, None) إذا نكمل أسئلة/ML
    """
    if gpa is None:
        return None, None

    # عدّل الحدود حسب رغبتك
    if gpa >= 80:
        return "MEDICINE", 0.95
    if 75 <= gpa < 80:
        return "DENTISTRY_PHARMACY", 0.85
    if 70 <= gpa < 75:
        return "ENGINEERING", 0.80
    if 65 <= gpa < 70:
        return "CYBER_CS", 0.75
    if 60 <= gpa < 65:
        return "BUSINESS_ADMIN", 0.70

    # أقل من 60 نخليه يكمّل أسئلة
    return None, None
