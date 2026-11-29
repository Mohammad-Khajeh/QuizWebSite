from django.db import models
from django.conf import settings
from django.utils import timezone


class Class(models.Model):
	name = models.CharField(
		max_length=100,
		verbose_name="نام کلاس"
	)

	description = models.TextField(
		blank=True,
		verbose_name="توضیحات"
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


class MembershipRequest(models.Model):

	class RequestType(models.TextChoices):
		STUDENT = "student", "دانش‌آموز"
		TEACHER = "teacher", "دبیر"

	class Status(models.TextChoices):
		PENDING = "pending", "در انتظار بررسی"
		APPROVED = "approved", "تأیید شده"
		REJECTED = "rejected", "رد شده"

	user = models.ForeignKey(
		settings.AUTH_USER_MODEL,
		on_delete=models.CASCADE,
		related_name="membership_requests",
		verbose_name="درخواست‌کننده"
	)

	classroom = models.ForeignKey(
		Class,
		on_delete=models.CASCADE,
		related_name="membership_requests",
		verbose_name="کلاس"
	)

	request_type = models.CharField(
		max_length=10,
		choices=RequestType.choices,
		verbose_name="نوع درخواست"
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

	decided_at = models.DateTimeField(
		null=True,
		blank=True,
		verbose_name="زمان بررسی"
	)

	class Meta:
		verbose_name = "درخواست عضویت"
		verbose_name_plural = "درخواست‌های عضویت"

		ordering = ["-requested_at"]

		constraints = [
			models.UniqueConstraint(
				fields=["user", "classroom", "request_type"],
				condition=models.Q(status="pending"),
				name="unique_pending_membership_request"
			)
		]

	def __str__(self):
		return f"{self.user} - {self.classroom}"


class ClassMembership(models.Model):
	student = models.ForeignKey(
		settings.AUTH_USER_MODEL,
		on_delete=models.CASCADE,
		related_name="class_memberships",
		verbose_name="دانش‌آموز"
	)

	classroom = models.ForeignKey(
		Class,
		on_delete=models.CASCADE,
		related_name="student_memberships",
		verbose_name="کلاس"
	)

	joined_at = models.DateTimeField(
		auto_now_add=True,
		verbose_name="زمان عضویت"
	)

	class Meta:
		verbose_name = "عضویت دانش‌آموز"
		verbose_name_plural = "عضویت دانش‌آموزان"

		constraints = [
			models.UniqueConstraint(
				fields=["student", "classroom"],
				name="unique_student_class_membership"
			)
		]

	def __str__(self):
		return f"{self.student} - {self.classroom}"


class TeachingAssignment(models.Model):
	teacher = models.ForeignKey(
		settings.AUTH_USER_MODEL,
		on_delete=models.CASCADE,
		related_name="teaching_assignments"
	)
	classroom = models.OneToOneField(
		Class,
		on_delete=models.CASCADE,
		related_name="teaching_assignment"
	)
	assigned_at = models.DateTimeField(auto_now_add=True)

	def __str__(self):
		return f"{self.teacher} - {self.classroom}"