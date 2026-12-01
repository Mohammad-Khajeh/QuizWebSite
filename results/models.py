from django.conf import settings
from django.db import models
from django.core.exceptions import ValidationError


class QuizAttempt(models.Model):

    class Status(models.TextChoices):
        IN_PROGRESS = "in_progress", "در حال انجام"
        COMPLETED = "completed", "تکمیل شده"
        EXPIRED = "expired", "پایان زمان"
        CANCELLED = "cancelled", "لغو شده"

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="quiz_attempts",
        verbose_name="دانش‌آموز"
    )

    quiz = models.ForeignKey(
        "quizzes.Quiz",
        on_delete=models.PROTECT,
        related_name="attempts",
        verbose_name="آزمون"
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.IN_PROGRESS,
        verbose_name="وضعیت تلاش"
    )

    time_limit_minutes = models.PositiveSmallIntegerField(
        verbose_name="مدت آزمون (دقیقه)"
    )

    started_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="زمان شروع"
    )

    expires_at = models.DateTimeField(
        verbose_name="زمان پایان مهلت"
    )

    finished_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="زمان پایان تلاش"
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
        on_delete=models.PROTECT,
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

    selected_choice_text = models.CharField(
        max_length=500,
        blank=True,
        verbose_name="متن گزینه انتخاب‌شده"
    )

    is_correct = models.BooleanField(
        null=True,
        blank=True,
        verbose_name="پاسخ صحیح است"
    )

    answered_at = models.DateTimeField(
        auto_now=True,
        verbose_name="زمان ثبت یا تغییر پاسخ"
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

        ordering = ["question_id"]

    def clean(self):
        super().clean()

        if self.attempt_id and self.question_id:
            if self.question.quiz_id != self.attempt.quiz_id:
                raise ValidationError(
                    "این سؤال متعلق به آزمون انتخاب‌شده نیست."
                )

        if self.selected_choice_id and self.question_id:
            if self.selected_choice.question_id != self.question_id:
                raise ValidationError(
                    "گزینه انتخاب‌شده متعلق به این سؤال نیست."
                )

    def save(self, *args, **kwargs):
        if self.selected_choice_id:
            self.selected_choice_text = self.selected_choice.text

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.attempt} - {self.question}"