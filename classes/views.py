from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Count, Q, Prefetch
from django.http import HttpRequest
from config.decorators import required_role
from .models import Class, ClassMembership, TeachingAssignment, MembershipRequest, MembershipRequest
from accounts.models import User
from . import forms

app_name = "classes"

@required_role("normal", "student")
def request_membership_view(request, class_id):
	if request.method == "POST":
		classroom = Class.objects.filter(id=class_id)
		if classroom:
			MembershipRequest.objects.create(user=request.user, classroom=classroom[0], request_type=MembershipRequest.RequestType.STUDENT)
			return redirect("classes:request_membership", class_id=1)
		else:
			return HttpResponse("چنین کلاسی پیدا نشد")

	classes = Class.objects.annotate(
		student_count=Count("student_memberships", distinct=True)
	).prefetch_related(
		Prefetch(
			"teaching_assignment",
			queryset=TeachingAssignment.objects.select_related("teacher")
		)
	)
	
	member_class_ids = ClassMembership.objects.filter(
		student=request.user
	).values_list("classroom_id", flat=True)
	
	requested_class_ids = MembershipRequest.objects.filter(
		user=request.user,
		request_type="student",
		status="pending"
	).values_list("classroom_id", flat=True)
	
	return render(
		request,
		"classes/display_classes_for_student.html",
		{"classes": classes, "member_class_ids": member_class_ids, "requested_class_ids": requested_class_ids, "active_page": "dashboard"}
	)

@required_role("student")
def student_classes_view(request):
    memberships = (
        ClassMembership.objects
        .filter(student=request.user)
        .select_related("classroom")
        .order_by("-joined_at")
    )

    context = {
        "memberships": memberships,
        "active_page": "dashboard"
    }
    if request.GET.get("take_quiz"):
    	context["quiz"] = True

    return render(
        request,
        "classes/student_classes.html",
        context
    )

@required_role("student")
def student_leaves_class_view(request: User, class_id):
	membership = get_object_or_404(ClassMembership, classroom__id=class_id, student=request.user).delete()
	if not ClassMembership.objects.filter(student=request.user).exists():
		request.user.role = "normal"; request.user.save(update_fields=["role"])
		return redirect("accounts:home")
	return redirect("classes:student_classes")

@required_role("teacher")
def managed_classes_view(request):
    classes = TeachingAssignment.objects.filter(teacher=request.user)
    
    return render(request, "classes/disply_teacher_classes.html", {"classes": classes, "active_page": "dashboard"})

@required_role("admin")
def manage_classes_view(request):
	classes = Class.objects.annotate(
		student_count=Count("student_memberships", distinct=True)
	).prefetch_related(
		Prefetch(
			"teaching_assignment",
			queryset=TeachingAssignment.objects.select_related("teacher")
		)
	)
	return render(
		request,
		"classes/display_classes.html",
		{"classes": classes, "active_page": "dashboard"}
	)

@required_role("admin")
def membership_requests_view(request: HttpRequest):
	if request.method == "POST":
		request_id = request.POST.get("request_id")
		decision = request.POST.get("decision")
		request_obj = MembershipRequest.objects.filter(id=request_id)
		request_obj.update(status=decision)
		if request_obj:
			if decision != "reject":
				user = User.objects.get(id=request_obj[0].user.id)
				if request_obj[0].request_type.lower() == "student":
					ClassMembership.objects.create(student=request_obj[0].user, classroom=request_obj[0].classroom)
					user.role = "student"; user.save(update_fields=["role"])
				else:
					TeachingAssignment.objects.create(teacher=request_obj[0].user, classroom=request_obj[0].classroom)
					user.role = "teacher"; user.save(update_fields=["role"])
					
	student_requests = MembershipRequest.objects.filter(
		request_type=MembershipRequest.RequestType.STUDENT,
		status=MembershipRequest.Status.PENDING
	).select_related("user", "classroom")
	
	teacher_requests = MembershipRequest.objects.filter(
		request_type=MembershipRequest.RequestType.TEACHER,
		status=MembershipRequest.Status.PENDING
	).select_related("user", "classroom")
	
	return render(request, "classes/membership_requests.html", {
		"student_requests": student_requests,
		"teacher_requests": teacher_requests,
		"active_page": "dashboard"
	})

@required_role("admin")
def approve_membership_request(request):
	pass

@required_role("admin")
def reject_membership_request(request):
	pass

@required_role("admin")
def create_new_class_view(request):
	if request.method == "POST":
		form = forms.CreateClassForm(request.POST)
		if form.is_valid():
			classroom = form.save()
			teacher = form.cleaned_data["teacher"]
			if teacher:
				if not TeachingAssignment.objects.filter(teacher=teacher).exists():
					teacher.role = "teacher"; teacher.save()
				TeachingAssignment.objects.create(teacher=teacher, classroom=classroom)
				
				
			return redirect("classes:manage_classes")
	else:
		form = forms.CreateClassForm()
	
	return render(request, "classes/create_class.html", context={"form": form, "active_page": "dashboard"})

@required_role("admin", "teacher")
def edit_class_view(request, class_id):
	classroom = Class.objects.get(id=class_id)
	if not classroom:
		return redirect("classes:manage_classes")
	
	form = forms.CreateClassForm(request.POST or None, instance=classroom)
	
	if request.method == "POST":
		if form.is_valid():
			teacher = form.cleaned_data["teacher"]
			if teacher:
				if not TeachingAssignment.objects.filter(teacher=teacher, classroom=classroom).exists():
					old_teacher = TeachingAssignment.objects.filter(classroom=classroom)
					if old_teacher:
						old_teacher[0].teacher.role = "normal"; old_teacher[0].teacher.save()
						old_teacher.delete()
					TeachingAssignment.objects.create(teacher=teacher, classroom=classroom)
					teacher.role = "teacher"; teacher.save()
			else:
				teacher = TeachingAssignment.objects.filter(classroom=classroom)
				if teacher:
					if TeachingAssignment.objects.filter(teacher=teacher[0].teacher).count() < 2:
						teacher[0].teacher.role = "normal"
						teacher[0].teacher.save()
					teacher.delete()
				
			form.save()
			return redirect("classes:manage_classes")
	
	return render(request, "classes/edit_class.html", {"form": form, "active_page": "dashboard"})

@required_role("admin")
def delete_class_view(request, class_id):
	classroom = get_object_or_404(Class, id=class_id)
	teacher = TeachingAssignment.objects.filter(classroom=classroom)
	if teacher:
		user = User.objects.get(id=teacher[0].teacher.id)
		user.role = "normal"
		user.save()
	teacher.delete()
	classroom.delete()
	
	return redirect("classes:manage_classes")

@required_role("admin")
def display_class_teachers(request):
	teachers = User.objects.filter(
		role="teacher"
	).prefetch_related(
		"teaching_assignments__classroom"
	)
	return render(request, "classes/display_teachers.html", {"teachers": teachers, "active_page": "dashboard"})

required_role("admin", "teacher")
def display_class_students(request, class_id):
	classroom = get_object_or_404(Class, id=class_id)
	
	if not classroom:
		return HttpResponse("این کلاس وجود ندارد")
	
	students = ClassMembership.objects.filter(classroom=classroom)
	
	return render(request, "classes/display_class_students.html", {"students": students, "classroom": classroom, "active_page": "dashboard"})

@required_role("admin")
def add_student_view(request, class_id):
	classroom = get_object_or_404(Class, id=class_id)
	form = forms.AddStudentsForm(
		request.POST or None,
		classroom=classroom
	)
	
	if request.method == "POST" and form.is_valid():
		for student in form.cleaned_data["students"]:
			ClassMembership.objects.create(
				student=student,
				classroom=classroom,
			)
			student.role = "student"
			student.save(update_fields=["role"])

	return render(request, "classes/add_students.html", {"form": form, "classroom": classroom, "active_page": "dashboard"})

@required_role("admin")
def add_teacher_view(request):
	if request.method == "POST":
		form = forms.AssignTeacherForm(request.POST)

		if form.is_valid():
			classroom = form.cleaned_data["classroom"]
			teacher = form.cleaned_data["teacher"]

			if TeachingAssignment.objects.filter(classroom=classroom).exists():
				form.add_error(
					"classroom",
					"این کلاس از قبل دبیر دارد."
				)
			else:
				TeachingAssignment.objects.create(
					teacher=teacher,
					classroom=classroom
				)
			
				teacher.role = "teacher"
				teacher.save(update_fields=["role"])

				return redirect("classes:manage_classes")

	else:
		form = forms.AssignTeacherForm()

	return render(request, "classes/add_teacher.html", {
		"form": form,
		"active_page": "dashboard"
	})

@required_role("admin")
def edit_teacher_assignment_view(request, assignment_id):
	assignment = get_object_or_404(
		TeachingAssignment,
		id=assignment_id
	)

	if request.method == "POST":
		form = forms.TeachingAssignmentForm(
			request.POST,
			instance=assignment
		)

		if form.is_valid():
			form.save()

			return redirect("classes:manage_classes")
	else:
		form = forms.TeachingAssignmentForm(
			instance=assignment
		)

	return render(
		request,
		"classes/edit_teacher_assignment.html",
		{
			"form": form,
			"assignment": assignment,
			"active_page": "dashboard"
		}
	)
	
@required_role("admin")
def remove_teacher_view(request, assignment_id):
	if request.method != "POST":
		return redirect("classes:teachers")

	assignment = TeachingAssignment.objects.filter(
		id=assignment_id
	).select_related("teacher").first()

	if assignment:
		teacher = assignment.teacher

		assignment.delete()

		# اگر دبیر کلاس دیگری ندارد، نقش او عادی شود
		if not teacher.teaching_assignments.exists():
			teacher.role = "normal"
			teacher.save(update_fields=["role"])

	return redirect("classes:teachers")

@required_role("admin")
def expel_student_view(request, class_id, student_id):
	ClassMembership.objects.filter(classroom__id=class_id, student__id=student_id).delete()
	if not ClassMembership.objects.filter(student__id=student_id).exists():
		user = User.objects.get(id=student_id)
		user.role = "normal"
		user.save()
	return redirect("classes:class_students", class_id=class_id)