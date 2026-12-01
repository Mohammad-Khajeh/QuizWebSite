from django.urls import path
from . import views

app_name = "classes"

urlpatterns = [
    path("request-membership/classes/<int:class_id>/", views.request_membership_view, name="request_membership"),
    path("student-classes/", views.student_classes_view, name="student_classes"),
    path("student-leaves-class/<int:class_id>/", views.student_leaves_class_view, name="student_leaves_class"),
    path("managed/", views.managed_classes_view, name="managed_classes"),
    path("management/", views.manage_classes_view, name="manage_classes"),
    path("management/membership-requests/", views.membership_requests_view, name="membership_requests"),
	path(
	"management/create/",
		views.create_new_class_view,
		name="create_new_class"
	),
	path(
		"management/<int:class_id>/edit/",
		views.edit_class_view,
		name="edit_class"
	),
	
	path(
		"management/<int:class_id>/delete/",
		views.delete_class_view,
		name="delete_class"
	),
	path("management/<int:class_id>/students/", views.display_class_students, name="class_students"),
	path("management/teachers/", views.display_class_teachers, name="teachers"),
	path(
		"management/<int:class_id>/add-student/",
		views.add_student_view,
		name="add_student"
	),
	path(
		"management/teacher/add/",
		views.add_teacher_view,
		name="add_teacher"
	),
	path(
		"management/teachers/change/<int:assignment_id>/",
		views.edit_teacher_assignment_view,
		name="change_teacher"
	),
	path(
		"management/teachers/remove/<int:assignment_id>/",
		views.remove_teacher_view,
		name="remove_teacher"
	),
	path(
	"management/<int:class_id>/students/<int:student_id>/expel",
	views.expel_student_view,
	name="expel_student"
	),
#	path(
#	"request-membership/<int:class_id>/",
#	views.request_membership,
#	name="request_membership"
#	)
]