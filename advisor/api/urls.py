from django.urls import path
from .views import StartSessionAPIView, SubmitAnswerAPIView, GetSessionAPIView

urlpatterns = [
    path("start/", StartSessionAPIView.as_view()),
    path("answer/", SubmitAnswerAPIView.as_view()),
    path("session/<int:session_id>/", GetSessionAPIView.as_view()),
]
