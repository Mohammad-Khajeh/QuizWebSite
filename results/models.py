from django.conf import settings
from django.db import models


class QuizAttempt(models.Model):

	class Status(models.TextChoices):
		IN_PROGRESS = "in_progress", "در حال انجام"
		COMPLETED = "completed", "تکمیل شده"
		EXPIRED = "expired", "پایان زمان"

	student = models.ForeignKey(
		settings.AUTH_USER_MODEL,
		on_delete=models.CASCADE,
		related_name="quiz_attempts",
		verbose_name="دانش‌آموز"
	)

	quiz = models.ForeignKey(
		"quizzes.Quiz",
		on_delete=models.CASCADE,
		related_name="attempts",
		verbose_name="آزمون"
	)

	status = models.CharField(
		max_length=20,
		choices=Status.choices,
		default=Status.IN_PROGRESS,
		verbose_name="وضعیت تلاش"
	)

	started_at = models.DateTimeField(
		auto_now_add=True,
		verbose_name="زمان شروع"
	)

	finished_at = models.DateTimeField(
		null=True,
		blank=True,
		verbose_name="زمان پایان"
	)

	score = models.PositiveIntegerField(
		default=0,
		verbose_name="نمره کسب‌شده"
	)

	class Meta:
		verbose_name = "تلاش آزمون"
		verbose_name_plural = "تلاش‌های آزمون"

		ordering = ["-started_at"]

	def __str__(self):
		return f"{self.student} - {self.quiz}"


class Answer(models.Model):

	attempt = models.ForeignKey(
		QuizAttempt,
		on_delete=models.CASCADE,
		related_name="answers",
		verbose_name="تلاش آزمون"
	)

	question = models.ForeignKey(
		"quizzes.Question",
		on_delete=models.CASCADE,
		related_name="answers",
		verbose_name="سؤال"
	)

	selected_choice = models.ForeignKey(
		"quizzes.Choice",
		on_delete=models.SET_NULL,
		null=True,
		blank=True,
		related_name="selected_answers",
		verbose_name="گزینه انتخاب‌شده"
	)

	is_correct = models.BooleanField(
		null=True,
		blank=True,
		verbose_name="پاسخ صحیح است"
	)

	answered_at = models.DateTimeField(
		auto_now=True,
		verbose_name="زمان پاسخ"
	)

	class Meta:
		verbose_name = "پاسخ"
		verbose_name_plural = "پاسخ‌ها"

		constraints = [
			models.UniqueConstraint(
				fields=["attempt", "question"],
				name="unique_question_answer_per_attempt"
			)
		]

	def __str__(self):
		return f"{self.attempt} - {self.question}"