from django.http import HttpResponse
from django.shortcuts import render, redirect
from django.db.models import Count, Q

from config.decorators import required_role
from .models import Class, ClassMembership
from accounts.models import User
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

@required_role("admin", "teacher")
def edit_class_view(request, class_id):
	classroom = Class.objects.get(id=class_id)
	if not classroom:
		return redirect("classes:manage_classes")
	
	form = forms.CreateClassForm(request.POST or None, instance=classroom)
	
	if request.method == "POST":
		if form.is_valid():
			form.save()
			return redirect("classes:manage_classes")
	
	return render(request, "classes/edit_class.html", {"form": form})

@required_role("admin")
def delete_class_view(request, class_id):
	classroom = Class.objects.filter(id=class_id).delete()
	
	return redirect("classes:manage_classes")

@required_role("admin")
def display_class_teachers(request):
	teachers = User.objects.filter(teaching_classes__isnull=False).distinct()
	return render(request, "classes/display_teachers.html", {"teachers": teachers})

required_role("admin", "teacher")
def display_class_students(request, class_id):
	classroom = Class.objects.get(id=class_id)
	
	if not classroom:
		return HttpResponse("این کلاس وجود ندارد")
	
	students = ClassMembership.objects.filter(status=ClassMembership.Status.APPROVED, classroom=classroom)
	
	return render(request, "classes/display_class_students.html", {"students": students, "classroom": classroom})

@required_role("admin")
def add_student_view(request, class_id):
	classroom = Class.objects.get(id=class_id)
	form = forms.AddStudentsForm(
		request.POST or None,
		classroom=classroom
	)
	
	if request.method == "POST" and form.is_valid():
		for student in form.cleaned_data["students"]:
			ClassMembership.objects.create(
				student=student,
				classroom=classroom,
				status=ClassMembership.Status.APPROVED
			)
			student.role = "student"
			student.save(update_fields=["role"])

	return render(request, "classes/add_students.html", {"form": form, "classroom": classroom})

@required_role("admin")
def add_teacher_view(request):
	if request.method == "POST":
		form = forms.AssignTeacherForm(request.POST)

		if form.is_valid():
			classroom = form.cleaned_data["classroom"]
			teacher = form.cleaned_data["teacher"]

			classroom.teacher = teacher
			classroom.save()
			teacher.role = "teacher"
			teacher.save(update_fields=["role"])
			
			return redirect("classes:manage_classes")
	else:
		form = forms.AssignTeacherForm()

	return render(request, "classes/add_teacher.html", {
		"form": form
	})
	

@required_role("admin")
def change_teacher_view(request, teacher_id):
	pass

@required_role("admin", "teacher")
def expel_student_view(request, class_id, student_id):
	ClassMembership.objects.get(student__id=student_id, status="approved").delete()
	User.objects.get(id=student_id).role = "normal"
	return redirect("classes:class_students", class_id=class_id)