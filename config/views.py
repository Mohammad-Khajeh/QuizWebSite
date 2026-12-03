from django.shortcuts import render
from django.contrib.auth.decorators import login_required

from .decorators import required_role

def home_view(request):
	return render(request, "config/home.html", {"active_page": "home"})

@login_required
def dashboard_view(request):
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
    
    context["active_page"] = "dashboard"
        
    return render(request, "config/dashboard.html", context)