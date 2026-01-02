from django.core.management.base import BaseCommand
from advisor.models import QuestionBank


QUESTIONS = [
    # ===== Health (8) =====
    {"text": "هل تحب مادة الأحياء؟", "feature_key": "like_biology", "question_type": "bool"},
    {"text": "هل تحب الكيمياء؟", "feature_key": "like_chemistry", "question_type": "bool"},
    {"text": "هل تحب العمل في المستشفى؟", "feature_key": "like_hospital", "question_type": "bool"},
    {"text": "هل تحب مساعدة الناس مباشرة؟", "feature_key": "like_help_people", "question_type": "bool"},
    {"text": "هل يناسبك العمل بنظام المناوبات؟", "feature_key": "comfortable_shift", "question_type": "bool"},
    {"text": "هل تحب التعامل مع المرضى؟", "feature_key": "patient_contact", "question_type": "bool"},
    {"text": "هل تخاف من الدم؟", "feature_key": "fear_blood", "question_type": "bool"},
    {"text": "هل تحب العمل في المختبرات والتحاليل؟", "feature_key": "like_lab_work", "question_type": "bool"},

    # ===== CS / Cyber (9) =====
    {"text": "هل تحب البرمجة؟", "feature_key": "like_programming", "question_type": "bool"},
    {"text": "هل تستمتع بحل الأخطاء في البرامج؟", "feature_key": "enjoy_debugging", "question_type": "bool"},
    {"text": "هل تحب حل المشكلات والألغاز؟", "feature_key": "like_problem_solving", "question_type": "bool"},
    {"text": "هل تحب الحاسوب والتقنية بشكل عام؟", "feature_key": "like_computers", "question_type": "bool"},
    {"text": "هل تحب الأمن السيبراني وحماية الحسابات؟", "feature_key": "like_cybersecurity", "question_type": "bool"},
    {"text": "هل تحب الشبكات والاتصالات؟", "feature_key": "like_networks", "question_type": "bool"},
    {"text": "هل تحب تحليل البيانات والأرقام؟", "feature_key": "like_data", "question_type": "bool"},
    {"text": "هل لديك فضول تجاه الذكاء الاصطناعي؟", "feature_key": "like_ai", "question_type": "bool"},
    {"text": "هل تحب الألعاب/البرمجة المتعلقة بالألعاب؟", "feature_key": "like_gaming", "question_type": "bool"},

    # ===== Engineering (8) =====
    {"text": "هل تحب الرياضيات؟", "feature_key": "like_math", "question_type": "bool"},
    {"text": "هل تحب الفيزياء؟", "feature_key": "like_physics", "question_type": "bool"},
    {"text": "هل تحب البناء والتخطيط؟", "feature_key": "like_building", "question_type": "bool"},
    {"text": "هل تهتم بالآلات وكيف تعمل؟", "feature_key": "like_machines", "question_type": "bool"},
    {"text": "هل تحب تصميم الأنظمة والحلول؟", "feature_key": "like_design_systems", "question_type": "bool"},
    {"text": "هل تحب الإلكترونيات والدوائر؟", "feature_key": "like_electronics", "question_type": "bool"},
    {"text": "هل تحب العمل على مشاريع طويلة؟", "feature_key": "like_projects", "question_type": "bool"},
    {"text": "هل تحب العمل اليدوي/الورش؟", "feature_key": "like_workshop", "question_type": "bool"},

    # ===== Admin / Business (8) =====
    {"text": "هل تحب الإدارة والتنظيم؟", "feature_key": "like_management", "question_type": "bool"},
    {"text": "هل تحب المحاسبة؟", "feature_key": "like_accounting", "question_type": "bool"},
    {"text": "هل تحب التسويق والإعلانات؟", "feature_key": "like_marketing", "question_type": "bool"},
    {"text": "هل تحب عالم الأعمال والتجارة؟", "feature_key": "like_business", "question_type": "bool"},
    {"text": "هل تحب التخطيط وترتيب المهام؟", "feature_key": "like_organization", "question_type": "bool"},
    {"text": "هل تحب القيادة واتخاذ القرار؟", "feature_key": "like_leadership", "question_type": "bool"},
    {"text": "هل تحب التعامل مع الأرقام؟", "feature_key": "like_numbers", "question_type": "bool"},
    {"text": "هل تحب المبيعات والإقناع؟", "feature_key": "like_sales", "question_type": "bool"},

    # ===== Media / Design (7) =====
    {"text": "هل تحب التصميم؟", "feature_key": "like_design", "question_type": "bool"},
    {"text": "هل تحب الرسم؟", "feature_key": "like_drawing", "question_type": "bool"},
    {"text": "هل تحب صناعة المحتوى؟", "feature_key": "like_content", "question_type": "bool"},
    {"text": "هل تحب الإعلام ووسائل التواصل؟", "feature_key": "like_media", "question_type": "bool"},
    {"text": "هل تحب التصوير؟", "feature_key": "like_photography", "question_type": "bool"},
    {"text": "هل تحب المونتاج والفيديو؟", "feature_key": "like_video", "question_type": "bool"},
    {"text": "هل تحب الكتابة وصياغة الأفكار؟", "feature_key": "like_writing", "question_type": "bool"},
]


class Command(BaseCommand):
    help = "Seed QuestionBank with 40 default questions."

    def add_arguments(self, parser):
        parser.add_argument(
            "--reset-order",
            action="store_true",
            help="Force reassign order from 0..n-1 for these questions.",
        )

    def handle(self, *args, **options):
        created = 0
        updated = 0

        for idx, q in enumerate(QUESTIONS):
            defaults = {
                "text": q["text"],
                "question_type": q.get("question_type", "bool"),
                "choices": q.get("choices", []),
                "is_active": True,
                "order": idx if options["reset_order"] else q.get("order", idx),
            }

            obj, was_created = QuestionBank.objects.update_or_create(
                feature_key=q["feature_key"],
                defaults=defaults,
            )
            if was_created:
                created += 1
            else:
                updated += 1

        self.stdout.write(self.style.SUCCESS(
            f"✅ Seed complete. Created: {created}, Updated: {updated}, Total seeded: {len(QUESTIONS)}"
        ))
