from django.urls import path
from . import views

app_name = "quizzes"

urlpatterns = [
    path("manage/", views.manage_quizzes_view, name="manage"),
	path("quizzes-of-teacher/<int:class_id>", views.display_quiz_of_teacher_view, name="quiz_of_teacher"),
	path("create-quiz/<int:class_id>", views.create_quiz_view, name="create_quiz"),
	path("edit-quiz/<int:quiz_id>/", views.edit_quiz_view, name="edit_quiz"),
	path("delete-quiz/<int:class_id>/<int:quiz_id>/", views.delete_quiz_view, name="delete_quiz"),
	path("show-quiz-for-teacher/<int:quiz_id>/", views.show_quiz_view, name="show_quiz"),
	path("class-quizzes/<int:class_id>/", views.class_quizzes_view, name="class_quizzes"),
	path("take-quiz/", views.take_quiz_view, name="take_quiz"),
	path("attempt-result/<int:attempt_id>", views.attempt_result_view, name="attempt_result"),
	path("cancel-attempt/", views.cancel_attempt_view, name="cancel_attempt")
]