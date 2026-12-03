from django.conf import settings
from django.db import models


class Quiz(models.Model):
	title = models.CharField(
		max_length=200,
		verbose_name="عنوان آزمون"
	)

	description = models.TextField(
		blank=True,
		max_length=500,
		verbose_name="توضیحات آزمون"
	)

	classroom = models.ForeignKey(
		"classes.Class",
		on_delete=models.CASCADE,
		related_name="quizzes",
		verbose_name="کلاس"
	)

	teacher = models.ForeignKey(
		settings.AUTH_USER_MODEL,
		on_delete=models.CASCADE,
		related_name="created_quizzes",
		verbose_name="معلم"
	)

	duration = models.PositiveIntegerField(
		verbose_name="مدت آزمون (دقیقه)"
	)

	is_active = models.BooleanField(
		default=False,
		verbose_name="فعال بودن آزمون"
	)

	created_at = models.DateTimeField(
		auto_now_add=True,
		verbose_name="تاریخ ایجاد"
	)

	class Meta:
		verbose_name = "آزمون"
		verbose_name_plural = "آزمون‌ها"

	def __str__(self):
		return self.title


class Question(models.Model):
	quiz = models.ForeignKey(
		Quiz,
		on_delete=models.CASCADE,
		related_name="questions",
		verbose_name="آزمون"
	)

	text = models.TextField(
		verbose_name="متن سؤال"
	)

	order = models.PositiveIntegerField(
		default=1,
		verbose_name="ترتیب سؤال"
	)

	score = models.PositiveIntegerField(
		default=1,
		verbose_name="نمره سؤال"
	)
	
	is_active = models.BooleanField(default=True)

	class Meta:
		verbose_name = "سؤال"
		verbose_name_plural = "سؤال‌ها"

		ordering = ["order"]

	def __str__(self):
		return f"{self.quiz.title} - سؤال {self.order}"


class Choice(models.Model):
	question = models.ForeignKey(
		Question,
		on_delete=models.CASCADE,
		related_name="choices",
		verbose_name="سؤال"
	)

	text = models.CharField(
		max_length=500,
		verbose_name="متن گزینه"
	)

	is_correct = models.BooleanField(
		default=False,
		verbose_name="گزینه صحیح"
	)

	order = models.PositiveIntegerField(
		default=1,
		verbose_name="ترتیب گزینه"
	)

	class Meta:
		verbose_name = "گزینه"
		verbose_name_plural = "گزینه‌ها"

		ordering = ["order"]

	def __str__(self):
		return self.text