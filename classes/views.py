from django.http import HttpResponse
from django.shortcuts import render, redirect
from django.db.models import Count, Q

from config.decorators import required_role
from .models import Class, ClassMembership
from . import forms

app_name = "classes"

@required_role("normal")
def request_membership_view(request):
    return HttpResponse("صفحه درخواست عضویت در کلاس")


@required_role("student")
def my_classes_view(request):
    return HttpResponse("صفحه کلاس‌های من")


@required_role("teacher")
def managed_classes_view(request):
    return HttpResponse("صفحه کلاس‌های تحت مدیریت معلم")


@required_role("admin")
def manage_classes_view(request):
	classes = Class.objects.annotate(student_count=Count("memberships", filter=Q(memberships__status=ClassMembership.Status.APPROVED), distinct=True))
	context = {"classes": classes}
	return render(request, "classes/display_classes.html", context)


@required_role("admin")
def membership_requests_view(request):
    return HttpResponse("صفحه درخواست‌های عضویت")

@required_role("admin")
def create_new_class_view(request):
	if request.method == "POST":
		form = forms.CreateClassForm(request.POST)
		if form.is_valid():
			form.save()
			return redirect("classes:manage_classes")
	else:
		form = forms.CreateClassForm()
	
	return render(request, "classes/create_class.html", context={"form": form})