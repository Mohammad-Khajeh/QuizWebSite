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

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context["active_page"] = "login"

        return context

def register_view(request):
    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":
        form = RegisterForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user, backend="django.contrib.auth.backends.ModelBackend")
            return redirect("accounts:home")
    else:
        form = RegisterForm()

    return render(request, "accounts/register.html", {"form": form, "active_page": "login"})

@login_required
def profile_view(request):
    return HttpResponse("صفحه مدیریت حساب کاربری")


@required_role("normal")
def teacher_request_view(request):
	return HttpResponse("صفحه درخواست عضویت دبیر")