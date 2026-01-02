from django.db import models
from django.conf import settings
from majors.models import Major


class QuestionBank(models.Model):
    QUESTION_TYPES = (
        ('bool', 'نعم / لا'),
        ('text', 'إجابة نصية'),
        ('choice', 'اختيارات'),
        ('number', 'رقم'),
    )

    text = models.TextField("نص السؤال")
    question_type = models.CharField("نوع السؤال", max_length=10, choices=QUESTION_TYPES, default='bool')

    feature_key = models.CharField(
        "مفتاح الميزة (Feature Key)",
        max_length=64,
        help_text="مثال: like_programming أو like_biology"
    )

    choices = models.JSONField(
        "الاختيارات (اختياري)",
        default=list,
        blank=True,
        help_text="مثال: ['أحب كثير', 'أحب', 'محايد', 'لا أحب']"
    )

    is_active = models.BooleanField("فعال؟", default=True)
    order = models.PositiveIntegerField("ترتيب مقترح", default=0)

    class Meta:
        verbose_name = "سؤال (بنك الأسئلة)"
        verbose_name_plural = "بنك الأسئلة"
        ordering = ['order', 'id']

    def __str__(self):
        return self.text[:60]


class AdvisorSession(models.Model):
    STATUS_CHOICES = (
        ('running', 'جارية'),
        ('done', 'مكتملة'),
    )

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        verbose_name="الطالب",
        limit_choices_to={'role': 'student'}
    )

    gpa = models.FloatField("المعدل", null=True, blank=True)
    free_text = models.TextField("وصف الطالب لنفسه (اختياري)", blank=True)

    features_json = models.JSONField("الميزات (Features)", default=dict, blank=True)

    status = models.CharField("حالة الجلسة", max_length=10, choices=STATUS_CHOICES, default='running')

    last_question = models.ForeignKey(
        QuestionBank,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="آخر سؤال"
    )

    recommended_major = models.ForeignKey(
        Major,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="التخصص المقترح"
    )

    confidence = models.FloatField("نسبة الثقة", null=True, blank=True)

    created_at = models.DateTimeField("تاريخ الإنشاء", auto_now_add=True)
    updated_at = models.DateTimeField("آخر تحديث", auto_now=True)

    class Meta:
        verbose_name = "جلسة إرشاد"
        verbose_name_plural = "جلسات الإرشاد"
        ordering = ['-created_at']

    def __str__(self):
        return f"جلسة {self.student} - {self.get_status_display()}"


class Answer(models.Model):
    note_text = models.TextField("ملاحظة (اختياري)", blank=True)
    session = models.ForeignKey(AdvisorSession, on_delete=models.CASCADE, related_name="answers", verbose_name="الجلسة")
    question = models.ForeignKey(QuestionBank, on_delete=models.CASCADE, verbose_name="السؤال")
    value_text = models.TextField("الإجابة", blank=True)
    created_at = models.DateTimeField("تاريخ الإجابة", auto_now_add=True)

    class Meta:
        verbose_name = "إجابة"
        verbose_name_plural = "الإجابات"
        unique_together = ('session', 'question')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.session.student} - {self.question.feature_key}"
