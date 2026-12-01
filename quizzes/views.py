from django.http import HttpResponse
from config.decorators import required_role
from django.shortcuts import render, redirect, get_object_or_404

from classes.models import TeachingAssignment, Class
from .models import Quiz
from .forms import QuizForm, QuestionFormSet


app_name = "quizzes"

#for teacher
@required_role("teacher")
def manage_quizzes_view(request):
    classes = TeachingAssignment.objects.filter(teacher=request.user)
    
    return render(request, "classes/disply_teacher_classes.html", {"classes": classes, "quiz": True})

@required_role("teacher")
def display_quiz_of_teacher_view(request, class_id):
	classroom = Class.objects.get(id=class_id)
	quizzes = Quiz.objects.filter(teacher=request.user, classroom=classroom)
	return render(request, "quizzes/display_quizzes_of_teacher.html", {"quizzes": quizzes})

@required_role("teacher")
def create_quiz_view(request, class_id):
	form = QuizForm(
		request.POST or None,
		teacher=request.user
	)
	if request.method == "POST":
		if form.is_valid():
			quiz = form.save(commit=False)
			quiz.teacher = request.user
			quiz.save()
			return redirect("quizzes:quiz_of_teacher", class_id=class_id)
	
	return render(request, "quizzes/add_quiz.html", {"form": form})

@required_role("teacher")
def edit_quiz_view(request, quiz_id):
	quiz = get_object_or_404(
		Quiz,
		id=quiz_id,
		teacher=request.user
	)

	if request.method == "POST":
		form = QuizForm(
			request.POST,
			instance=quiz,
			teacher=request.user
		)

		formset = QuestionFormSet(
		    request.POST,
		    instance=quiz
		)
		
		if form.is_valid() and formset.is_valid():
			form.save()
		
		    # ذخیره سؤال‌ها و حذف سؤال‌های علامت‌خورده
			formset.save()
		
			for question_form in formset.forms:
		
		        # سؤال حذف‌شده را نادیده بگیر
				if (formset.can_delete and question_form in formset.deleted_forms):
					continue
		
		        # فرم خالی یا بدون تغییر را نادیده بگیر
				if not question_form.has_changed():
					continue
		
				question = question_form.instance
		
		        # فقط سؤال ذخیره‌شده
				if question.pk:
					question_form.save_options(question)
		   
			return redirect(
				"quizzes:quiz_of_teacher",
				class_id=quiz.classroom.id
			)

	else:
		form = QuizForm(
			instance=quiz,
			teacher=request.user
		)

		formset = QuestionFormSet(
			instance=quiz
		)

	return render(
		request,
		"quizzes/edit_quiz.html",
		{
			"form": form,
			"formset": formset,
			"quiz": quiz
		}
	)
	
@required_role("teacher")
def delete_quiz_view(request, class_id, quiz_id):
	get_object_or_404(Quiz, id=quiz_id).delete()
	return redirect("quizzes:quiz_of_teacher", class_id)

@required_role("teacher")
def show_quiz_view(request, quiz_id):
	quiz = get_object_or_404(Quiz, id=quiz_id)
	
	return render(request, "quizzes/show_quiz.html", {"quiz": quiz})

#for student
@required_role("student")
def class_quizzes_view(request, class_id):
	quizzes = Quiz.objects.filter(classroom=class_id)
	
	return render(request, "quizzes/class_quizzes.html", {"quizzes": quizzes})
	
#Take quiz
@required_role("student")
def take_quiz_view(request, quiz_id):
	pass