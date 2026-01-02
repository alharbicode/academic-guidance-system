from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render
from majors.models import Major
from advisor.models import AdvisorSession

@staff_member_required
def majors_page(request):
    q = request.GET.get("q", "").strip()

    qs = Major.objects.all().order_by("name")
    if q:
        qs = qs.filter(name__icontains=q)

    # إحصائيات
    majors_count = qs.count()
    used_majors_count = AdvisorSession.objects.filter(
        status="done", recommended_major__isnull=False
    ).values("recommended_major").distinct().count()

    unused_majors_count = majors_count - used_majors_count

    context = {
        "majors": qs,
        "q": q,
        "majors_count": majors_count,
        "used_majors_count": used_majors_count,
        "unused_majors_count": max(unused_majors_count, 0),
    }
    return render(request, "admin/majors_page.html", context)
