from django.urls import path
from django.template.response import TemplateResponse
from django.utils import timezone
from django.db.models import Count
from datetime import timedelta
import json
from django.contrib import admin


from users.models import User
from majors.models import Major
from advisor.models import AdvisorSession
from django.contrib.admin.models import LogEntry


def _last_6_months():
    now = timezone.now()
    months = []
    for i in range(5, -1, -1):
        dt = (now.replace(day=1) - timedelta(days=30*i))
        months.append(dt)
    labels = [m.strftime("%b %Y") for m in months]
    return months, labels


def dashboard_view(request):
    if not request.user.is_staff:
        from django.http import HttpResponseForbidden
        return HttpResponseForbidden("غير مصرح لك بالدخول.")

    users_count = User.objects.count()
    majors_count = Major.objects.count()
    sessions_done_count = AdvisorSession.objects.filter(status="done").count()

    pie_qs = (AdvisorSession.objects
              .filter(status="done", recommended_major__isnull=False)
              .values("recommended_major__name")
              .annotate(c=Count("id"))
              .order_by("-c")[:8])

    pie_labels = [x["recommended_major__name"] for x in pie_qs] or ["لا توجد بيانات"]
    pie_values = [x["c"] for x in pie_qs] or [1]

    months, line_labels = _last_6_months()
    line_values = []
    for m in months:
        start = m.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        end = (start + timedelta(days=32)).replace(day=1)
        cnt = AdvisorSession.objects.filter(status="done", updated_at__gte=start, updated_at__lt=end).count()
        line_values.append(cnt)

    bar_labels = line_labels
    bar_users = []
    bar_sessions = line_values[:]
    for m in months:
        start = m.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        end = (start + timedelta(days=32)).replace(day=1)
        bar_users.append(User.objects.filter(date_joined__gte=start, date_joined__lt=end).count())

    recent_actions = []
    for e in LogEntry.objects.select_related("user").order_by("-action_time")[:8]:
        recent_actions.append({
            "time": e.action_time.strftime("%Y-%m-%d %H:%M"),
            "type": e.content_type.name if e.content_type else "system",
            "text": f"{e.user.username} - {e.get_change_message()}",
        })

    context = dict(
        admin.site.each_context(request),
        users_count=users_count,
        majors_count=majors_count,
        sessions_done_count=sessions_done_count,

        line_labels=json.dumps(line_labels, ensure_ascii=False),
        line_values=json.dumps(line_values, ensure_ascii=False),

        pie_labels=json.dumps(pie_labels, ensure_ascii=False),
        pie_values=json.dumps(pie_values, ensure_ascii=False),

        bar_labels=json.dumps(bar_labels, ensure_ascii=False),
        bar_users=json.dumps(bar_users, ensure_ascii=False),
        bar_sessions=json.dumps(bar_sessions, ensure_ascii=False),

        recent_actions=recent_actions,
    )

    return TemplateResponse(request, "admin/dashboard.html", context)


_original_get_urls = admin.site.get_urls

def get_urls():
    urls = _original_get_urls()
    custom_urls = [
        path("dashboard/", admin.site.admin_view(dashboard_view), name="dashboard"),
    ]
    return custom_urls + urls

admin.site.get_urls = get_urls
