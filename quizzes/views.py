from django.http import HttpResponse, HttpResponseBadRequest
from config.decorators import required_role
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone

from datetime import timedelta

from classes.models import TeachingAssignment, Class, ClassMembership
from .models import Quiz, Question, Choice
from results.models import QuizAttempt, Answer
from .forms import QuizForm, QuestionFormSet


app_name = "quizzes"

#for teacher
@required_role("teacher")
def manage_quizzes_view(request):
    classes = TeachingAssignment.objects.filter(teacher=request.user)
    
    return render(request, "classes/disply_teacher_classes.html", {"classes": classes, "quiz": True, "active_page": "dashboard"})

@required_role("teacher")
def display_quiz_of_teacher_view(request, class_id):
	classroom = Class.objects.get(id=class_id)
	quizzes = Quiz.objects.filter(teacher=request.user, classroom=classroom)
	return render(request, "quizzes/display_quizzes_of_teacher.html", {"quizzes": quizzes, "active_page": "dashboard"})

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
	
	return render(request, "quizzes/add_quiz.html", {"form": form, "active_page": "dashboard"})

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

            # ذخیره اطلاعات آزمون
            form.save()

            # غیرفعال کردن سؤال‌های علامت‌خورده برای حذف
            for question_form in formset.deleted_forms:
                question = question_form.instance

                question.is_active = False
                question.save(update_fields=["is_active"])

            # ذخیره سؤال‌های جدید و ویرایش‌شده
            for question_form in formset.forms:

                if question_form in formset.deleted_forms:
                    continue

                if not question_form.has_changed():
                    continue

                question = question_form.save(commit=False)
                question.quiz = quiz
                question.is_active = True
                question.save()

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

        # فقط سؤال‌های فعال در فرم ویرایش نمایش داده شوند
        formset = QuestionFormSet(
            instance=quiz,
            queryset=Question.objects.filter(
                quiz=quiz,
                is_active=True
            )
        )

    return render(
        request,
        "quizzes/edit_quiz.html",
        {
            "form": form,
            "formset": formset,
            "quiz": quiz,
            "active_page": "dashboard"
        }
    )
	
@required_role("teacher")
def delete_quiz_view(request, class_id, quiz_id):
	get_object_or_404(Quiz, id=quiz_id).delete()
	return redirect("quizzes:quiz_of_teacher", class_id)

@required_role("teacher")
def show_quiz_view(request, quiz_id):
	quiz = get_object_or_404(Quiz, id=quiz_id)
	
	return render(request, "quizzes/show_quiz.html", {"quiz": quiz, "active_page": "dashboard"})

#for student
@required_role("student")
def class_quizzes_view(request, class_id):
	quizzes = Quiz.objects.filter(classroom=class_id)
	
	return render(request, "quizzes/class_quizzes.html", {"quizzes": quizzes, "active_page": "dashboard"})
	
#Take quiz
@required_role("student")
def take_quiz_view(request):
	if request.method == "POST":
		quiz_id = request.POST.get("quiz_id")
		quiz = get_object_or_404(Quiz, id=quiz_id)
		question_number = request.POST.get("question_number")
	else:
		quiz_id = request.GET.get("quiz_id")
		question_number = request.GET.get("question_number", 1)
		quiz = get_object_or_404(Quiz, id=quiz_id)
		attempt = QuizAttempt.objects.create(student=request.user, quiz=quiz, time_limit_minutes=quiz.duration, expires_at=timezone.now() + timedelta(minutes=quiz.duration))
		request.session[f"attempt_{quiz.id}"] = attempt.id
	
	try:
		question_number = int(question_number)
	except (TypeError, ValueError):
		question_number = 1


	questions = quiz.questions.filter(is_active=True).order_by("id")
	total_questions = questions.count()

	if total_questions == 0:
		return render(
			request,
			"quizzes/empty_quiz.html",
			{"quiz": quiz, "active_page": "dashboard"}
		)

	if question_number < 1 or question_number > total_questions:
		return render(
			request,
			"quizzes/empty_quiz.html",
			{"quiz": quiz, "active_page": "dashboard"}
		)
	
	#POST
	if request.method == "POST":
		selected_choice_id = request.POST.get("selected_choice")
		if selected_choice_id is not None:
			selected_choice_id = int(selected_choice_id)
		navigation = request.POST.get("navigation")
	
		if navigation not in ("next", "previous"):
			return HttpResponse("درخواست نامعتبر است")
	
		now = timezone.now()
		
		attempt_id = request.session.get(f"attempt_{quiz.id}")

		if not attempt_id:
			return redirect("quizzes:class_quizzes", quiz.classroom.id)
		
		attempt = get_object_or_404(QuizAttempt, id=attempt_id, student=request.user, quiz=quiz)
		
		# بررسی پایان مهلت آزمون
		if now >= attempt.expires_at or attempt.status != "in_progress":
			if not attempt != "in_progress":
				attempt.status = QuizAttempt.Status.EXPIRED
				attempt.finished_at = now
				questions_count = attempt.quiz.questions.count()
				correct_count = attempt.answers.filter(is_correct=True).count()
				if questions_count != 0:
					attempt.score = correct_count / questions_count * 100
				attempt.save(update_fields=["status", "finished_at", "score"])
		
			return redirect(
				"quizzes:attempt_result",
				attempt_id=attempt.id
			)
	
		# دریافت گزینه انتخاب‌شده
		question = questions[question_number - 1]
		if selected_choice_id:
			selected_choice = get_object_or_404(
				Choice,
				id=selected_choice_id,
				question=question
			)
			# ثبت یا بروزرسانی پاسخ
			Answer.objects.update_or_create(
				attempt=attempt,
				question=question,
				defaults={
					"selected_choice": selected_choice,
					"is_correct": selected_choice.is_correct,
				}
			)
	
		elif navigation == "next":
			return HttpResponse("لطفاً یک گزینه انتخاب کنید")
	
		# اگر کاربر درخواست سؤال بعدی را دارد
		if navigation == "next":
	
			# اگر سؤال فعلی آخرین سؤال باشد
			if question_number >= total_questions:
				attempt.status = QuizAttempt.Status.COMPLETED
				attempt.finished_at = now
				questions_count = attempt.quiz.questions.filter(is_active=True).count()
				correct_count = attempt.answers.filter(is_correct=True).count()
				if questions_count != 0:
					attempt.score = correct_count / questions_count * 100
				attempt.save(
					update_fields=["status", "finished_at", "score"]
				)
	
				return redirect(
					"quizzes:attempt_result",
					attempt_id=attempt.id
				)
	
			question_number += 1
	
		# اگر کاربر درخواست سؤال قبلی را دارد
		elif navigation == "previous":
			question_number -= 1
		
		

	question = questions.filter(is_active=True)[question_number - 1]
	choices = question.choices.all()
	

	context = {
		"quiz": quiz,
		"question": question,
		"choices": choices,
		"question_number": question_number,
		"total_questions": total_questions,
		"attempt": attempt,
		"active_page": "dashboard"
	}

	return render(
		request,
		"quizzes/take_quiz.html",
		context
	)
	
@required_role("student")
def attempt_result_view(request, attempt_id):
	attempt = get_object_or_404(QuizAttempt, id=attempt_id, student=request.user)

	questions = attempt.quiz.questions.filter(is_active=True)
	total_questions = questions.count()

	correct_count = attempt.answers.filter(is_correct=True).count()

	if total_questions > 0:
		score_percent = round(correct_count / total_questions * 100,2)
	else:
		score_percent = 0

	return render(request, "quizzes/attempt_result.html", {
		"attempt": attempt,
		"correct_count": correct_count,
		"total_questions": total_questions,
		"score_percent": score_percent,
		"active_page": "dashboard"
	})


@required_role("student")
def cancel_attempt_view(request):
    attempt_id = request.POST.get("attempt_id")
    
    if not attempt_id or not attempt_id.isdigit():
        return HttpResponseBadRequest("شناسه آزمون نامعتبر است.")

    attempt = get_object_or_404(
        QuizAttempt,
        id=int(attempt_id),
        student=request.user
    )

    attempt.status = QuizAttempt.Status.CANCELLED
    attempt.finished_at = timezone.now()

    questions_count = attempt.quiz.questions.filter(
        is_active=True
    ).count()

    correct_count = attempt.answers.filter(
        is_correct=True
    ).count()

    if questions_count:
        attempt.score = correct_count / questions_count * 100

    attempt.save(
        update_fields=["status", "finished_at", "score"]
    )

    return redirect(
        "quizzes:attempt_result",
        attempt_id=attempt.id
    )