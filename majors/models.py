from django.db import models

class Major(models.Model):
    CATEGORY_CHOICES = [
        ("health", "الصحي"),
        ("engineering", "الهندسي"),
        ("cs", "الحاسوب وتقنية المعلومات"),
        ("admin", "الإداري"),
        ("media", "الإعلام والتصميم"),
        ("other", "أخرى"),
    ]

    name = models.CharField("اسم التخصص", max_length=150)
    category = models.CharField("المجال/الكلية", max_length=30, choices=CATEGORY_CHOICES, default="other")
    description = models.TextField("وصف التخصص", blank=True)

    class Meta:
        verbose_name = "تخصص جامعي"
        verbose_name_plural = "التخصصات الجامعية"

    def __str__(self):
        return self.name
