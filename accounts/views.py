from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.views import LoginView
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required

from .forms import RegisterForm
from config.decorators import required_role

app_name = "accounts"

class UserLoginView(LoginView):
    template_name = "accounts/login.html"
    redirect_authenticated_user = True


def register_view(request):
    if request.user.is_authenticated:
        return redirect("accounts:home")

    if request.method == "POST":
        form = RegisterForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("accounts:home")
    else:
        form = RegisterForm()

    return render(request, "accounts/register.html", {"form": form})


@login_required
def home_view(request):
    user = request.user
    context = {"user": user}

    if user.role == "normal":
        context.update({
            "page_title": "خانه",
            "welcome_text": "به سایت آزمون خوش آمدید.",
            "role_description": "حساب کاربری عادی",
        })

    elif user.role == "student":
        context.update({
            "page_title": "داشبورد دانش‌آموز",
            "welcome_text": "به پنل دانش‌آموزی خوش آمدید.",
            "role_description": "دانش‌آموز",
        })

    elif user.role == "teacher":
        context.update({
            "page_title": "داشبورد معلم",
            "welcome_text": "به پنل مدیریت آموزشی خوش آمدید.",
            "role_description": "معلم",
        })

    elif user.role == "admin":
        context.update({
            "page_title": "داشبورد مدیریت",
            "welcome_text": "به پنل مدیریت سایت آزمون خوش آمدید.",
            "role_description": "مدیر سایت",
        })

    return render(request, "accounts/home.html", context)


@login_required
def profile_view(request):
    return HttpResponse("صفحه مدیریت حساب کاربری")


@required_role("normal")
def teacher_request_view(request):
    return HttpResponse("صفحه درخواست نقش معلم")