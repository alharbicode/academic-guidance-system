from django.urls import path
from . import views

urlpatterns = [
    # صفحة قائمة التخصصات
    path("majors/", views.majors_list, name="web_majors"),
    # صفحة تفاصيل تخصص واحد
    path("majors/<int:major_id>/", views.major_detail, name="web_major_detail"),

    # صفحات الـ advisor
    path("advisor/start/", views.advisor_start, name="web_advisor_start"),
    path("advisor/q/", views.advisor_question, name="web_advisor_question"),
    path("advisor/result/<int:session_id>/", views.advisor_result, name="web_advisor_result"),

    # الصفحات العامة
    path("", views.home, name="web_home"),
    path("auth/register/", views.register_view, name="web_register"),
    path("auth/login/", views.login_view, name="web_login"),
    path("auth/logout/", views.logout_view, name="web_logout"),

    # صفحة الكليات
    path("colleges/", views.colleges_view, name="web_colleges"),
]
