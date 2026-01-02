def recommend_by_gpa(gpa: float, category: str):
    """
    قواعد بسيطة قوية لمشروع التخرج.
    category = اختيار الطالب للمجال (health/cs/engineering/admin/media/other)
    """
    gpa = float(gpa)

    # قواعدك الأساسية (تقدر تغير الأسماء لتطابق تخصصاتك)
    if gpa >= 80:
        return ("الطب البشري", 0.90)
    if gpa >= 75:
        return ("طب الأسنان / الصيدلة", 0.85)
    if gpa >= 70:
        return ("الهندسة", 0.80)
    if gpa >= 65:
        return ("الأمن السيبراني / علوم الحاسوب", 0.78)
    if gpa >= 60:
        return ("التخصصات الإدارية", 0.70)

    # أقل من 60
    if category == "cs":
        return ("مسارات تقنية مناسبة (أساسيات حاسوب)", 0.62)
    if category == "engineering":
        return ("مسارات تطبيقية/دبلومات", 0.60)
    return ("مسارات عامة مناسبة", 0.58)
