from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render
from users.models import User

@staff_member_required
def users_page(request):
    role = request.GET.get("role", "all")
    q = request.GET.get("q", "").strip()

    qs = User.objects.all().order_by("-date_joined")

    if role != "all":
        qs = qs.filter(role=role)

    if q:
        qs = qs.filter(username__icontains=q)

    context = {
        "users": qs[:200],  # حد بسيط
        "role": role,
        "q": q,
        "users_count": qs.count(),
        "students_count": qs.filter(role="student").count(),
        "admins_count": qs.filter(role="admin").count(),
    }
    return render(request, "admin/users_page.html", context)
