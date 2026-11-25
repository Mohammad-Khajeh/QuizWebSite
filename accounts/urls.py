from django.urls import path
from django.contrib.auth.views import LogoutView
from . import views

app_name = "accounts"

urlpatterns = [
    path("profile/", views.profile_view, name="profile"),
    path("teacher-request/", views.teacher_request_view, name="teacher_request"),

    path("login/", views.UserLoginView.as_view(), name="login"),
    path("register/", views.register_view, name="register"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("home/", views.home_view, name="home"),
]