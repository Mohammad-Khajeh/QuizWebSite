from django.conf import settings
from django.db import models


class Class(models.Model):
	name = models.CharField(
		max_length=100,
		verbose_name="نام کلاس"
	)

	description = models.TextField(
		blank=True,
		verbose_name="توضیحات"
	)

	teacher = models.ForeignKey(
		settings.AUTH_USER_MODEL,
		on_delete=models.CASCADE,
		null=True,
		blank=True,
		related_name="teaching_classes",
		verbose_name="معلم"
	)

	created_at = models.DateTimeField(
		auto_now_add=True,
		verbose_name="تاریخ ایجاد"
	)

	class Meta:
		verbose_name = "کلاس"
		verbose_name_plural = "کلاس‌ها"

	def __str__(self):
		return self.name


class ClassMembership(models.Model):

	class Status(models.TextChoices):
		PENDING = "pending", "در انتظار بررسی"
		APPROVED = "approved", "تأیید شده"
		REJECTED = "rejected", "رد شده"

	student = models.ForeignKey(
		settings.AUTH_USER_MODEL,
		on_delete=models.CASCADE,
		related_name="class_memberships",
		verbose_name="دانش‌آموز"
	)

	classroom = models.ForeignKey(
		Class,
		on_delete=models.CASCADE,
		related_name="memberships",
		verbose_name="کلاس"
	)

	status = models.CharField(
		max_length=10,
		choices=Status.choices,
		default=Status.PENDING,
		verbose_name="وضعیت درخواست"
	)

	requested_at = models.DateTimeField(
		auto_now_add=True,
		verbose_name="زمان درخواست"
	)

	approved_at = models.DateTimeField(
		null=True,
		blank=True,
		verbose_name="زمان تأیید"
	)

	class Meta:
		verbose_name = "درخواست عضویت"
		verbose_name_plural = "درخواست‌های عضویت"

		constraints = [
			models.UniqueConstraint(
				fields=["student", "classroom"],
				condition=models.Q(status="pending"),
				name="unique_pending_student_class_request"
			)
		]

	def __str__(self):
		return f"{self.student} - {self.classroom}"