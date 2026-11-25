from django.urls import path
from . import views

app_name = "quizzes"

urlpatterns = [
    path("available/", views.available_quizzes_view, name="available"),
    path("manage/", views.manage_quizzes_view, name="manage"),
]