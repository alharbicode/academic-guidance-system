from django.shortcuts import render
from django.utils import timezone
from datetime import timedelta
from django.contrib.admin.views.decorators import staff_member_required
from django.http import HttpResponse
from django.db.models import Count
import csv
import json

from advisor.models import AdvisorSession


def _last_6_months():
    """
    ترجع:
    - months: قائمة تواريخ لأول يوم في كل شهر (آخر 6 أشهر)
    - labels: نفس الأشهر كنص للعرض في الشارت
    """
    months = []
    labels = []
    today = timezone.now()

    for i in range(6):
        month = today - timedelta(days=30 * i)
        first_day = month.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        months.append(first_day)
        labels.append(first_day.strftime("%Y-%m"))

    months.reverse()
    labels.reverse()
    return months, labels


@staff_member_required
def reports_view(request):
    period = request.GET.get("period", "7")
    major = request.GET.get("major", "all")

    qs = AdvisorSession.objects.filter(status="done").select_related(
        "student",
        "recommended_major",
    )

    # فلترة بالمدة
    if period == "7":
        qs = qs.filter(created_at__gte=timezone.now() - timedelta(days=7))
    elif period == "30":
        qs = qs.filter(created_at__gte=timezone.now() - timedelta(days=30))

    # فلترة بالتخصص
    if major != "all":
        qs = qs.filter(recommended_major__name=major)

    # قائمة التخصصات
    majors_list = list(
        AdvisorSession.objects.filter(status="done", recommended_major__isnull=False)
        .values_list("recommended_major__name", flat=True)
        .distinct()
    )

    # pie chart
    pie_qs = (
        qs.filter(recommended_major__isnull=False)
        .values("recommended_major__name")
        .annotate(c=Count("id"))
        .order_by("-c")[:8]
    )

    pie_labels = [x["recommended_major__name"] for x in pie_qs] or ["لا توجد بيانات"]
    pie_values = [x["c"] for x in pie_qs] or [1]

    # line chart آخر 6 أشهر
    months, line_labels = _last_6_months()
    line_values = []
    for m in months:
        start = m.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        end = (start + timedelta(days=32)).replace(day=1)
        line_values.append(
            qs.filter(created_at__gte=start, created_at__lt=end).count()
        )

    context = {
        "pie_labels": json.dumps(pie_labels, ensure_ascii=False),
        "pie_values": json.dumps(pie_values, ensure_ascii=False),
        "line_labels": json.dumps(line_labels, ensure_ascii=False),
        "line_values": json.dumps(line_values, ensure_ascii=False),
        "majors_list": majors_list,
        "selected_major": major,
        "selected_period": period,
    }

    # 👈 أهم سطر: هذا اللي كان مفقود فعليًا داخل الدالة
    return render(request, "admin/reports.html", context)


@staff_member_required
def export_reports_excel(request):
    period = request.GET.get("period", "7")
    major = request.GET.get("major", "all")

    qs = AdvisorSession.objects.filter(status="done").select_related(
        "student",
        "recommended_major",
    )

    if period == "7":
        qs = qs.filter(created_at__gte=timezone.now() - timedelta(days=7))
    elif period == "30":
        qs = qs.filter(created_at__gte=timezone.now() - timedelta(days=30))

    if major != "all":
        qs = qs.filter(recommended_major__name=major)

    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="advisor_reports.csv"'

    writer = csv.writer(response)
    writer.writerow(["الطالب", "التخصص المقترح", "نسبة الثقة", "التاريخ"])

    for s in qs.order_by("-created_at"):
        writer.writerow([
            s.student.username if s.student else "",
            s.recommended_major.name if s.recommended_major else "",
            round(s.confidence or 0, 2),
            s.created_at.strftime("%Y-%m-%d %H:%M"),
        ])

    return response
