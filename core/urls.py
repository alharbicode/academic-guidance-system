from django.contrib import admin
from django.urls import path, include
from django.contrib.admin.views.decorators import staff_member_required

from advisor.dashboard_view import dashboard_view
from advisor.reports_view import reports_view, export_reports_excel
from advisor.users_page import users_page
from advisor.majors_page import majors_page


urlpatterns = [
    # ✅ موقع الطالب (لازم أول شيء)
    path("", include("web.urls")),

    # ✅ لوحة التحكم الأدمن
    path("admin/dashboard/", staff_member_required(dashboard_view), name="admin_dashboard"),
    path("admin/users-page/", users_page, name="admin_users_page"),
    path("admin/majors-page/", majors_page, name="admin_majors_page"),
    path("admin/reports/export/", export_reports_excel, name="admin_reports_export"),
    path("admin/reports/", reports_view, name="admin_reports"),
    path("admin/", admin.site.urls),

    # ✅ API
    path("api/advisor/", include("advisor.api.urls")),
]
