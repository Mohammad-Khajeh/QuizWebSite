from django.http import HttpResponse, JsonResponse
from django.shortcuts import render, get_object_or_404
from django.template.loader import render_to_string
from django.db.models import Q, Count

from config.decorators import required_role
from .models import QuizAttempt

app_name = "results"

@required_role("student")
def my_results_view(request):
	attempts = QuizAttempt.objects.filter(
		student=request.user,
		status__in=[
			QuizAttempt.Status.COMPLETED,
			QuizAttempt.Status.EXPIRED,
		]
	).select_related(
		"quiz"
	).annotate(
		correct_count=Count(
			"answers",
			filter=Q(answers__is_correct=True),
			distinct=True
		),
		total_questions=Count(
			"quiz__questions",
			filter=Q(quiz__questions__is_active=True),
			distinct=True
		)
	).order_by(
		"-finished_at"
	)
	
	return render(
		request,
		"results/my_results.html",
		{
			"attempts": attempts,
			"active_page": "dashboard"
		}
	)

@required_role("student")
def attempts_window_view(request):
	direction = request.GET.get("direction", "older")
	cursor_id = request.GET.get("cursor")
	limit = min(int(request.GET.get("limit", 10)), 10)

	if direction not in ["older", "newer"]:
		return JsonResponse(
			{"error": "Invalid direction"},
			status=400
		)

	# فقط نتایج مربوط به کاربر واردشده
	attempts = QuizAttempt.objects.filter(
		student=request.user,
		finished_at__isnull=False
	).select_related(
		"quiz",
		"student"
	).annotate(
		correct_count=Count(
			"answers",
			filter=Q(answers__is_correct=True),
			distinct=True
		),
		total_questions=Count(
			"quiz__questions",
			distinct=True
		)
	)

	# ترتیب نتایج: جدیدترین در بالا
	attempts = attempts.order_by(
		"-finished_at",
		"-id"
	)

	if cursor_id:
		cursor = get_object_or_404(
			QuizAttempt,
			id=cursor_id,
			student=request.user,
			finished_at__isnull=False
		)

		if direction == "older":
			attempts = attempts.filter(
				Q(finished_at__lt=cursor.finished_at)
				| Q(
					finished_at=cursor.finished_at,
					id__lt=cursor.id
				)
			)

		else:
			attempts = attempts.filter(
				Q(finished_at__gt=cursor.finished_at)
				| Q(
					finished_at=cursor.finished_at,
					id__gt=cursor.id
				)
			)

			# برای گرفتن نزدیک‌ترین نتایج جدیدتر
			attempts = attempts.order_by(
				"finished_at",
				"id"
			)

	# یک نتیجه اضافه می‌گیریم تا بفهمیم صفحه بعدی وجود دارد یا نه
	attempts = list(attempts[:limit + 1])

	has_more = len(attempts) > limit

	attempts = attempts[:limit]

	# در درخواست newer، نتایج را دوباره از جدید به قدیمی مرتب می‌کنیم
	if direction == "newer":
		attempts.reverse()

	items = []

	for attempt in attempts:
		html = render_to_string(
			"results/_result_item.html",
			{"attempt": attempt},
			request=request
		)

		items.append({
			"id": attempt.id,
			"html": html
		})

	return JsonResponse({
		"items": items,
		"has_more": has_more
	})