from django.db import models
from django.contrib.auth.models import AbstractUser

# Create your models here.


class User(AbstractUser):
	ROLE_CHOICES = [
		("normal", "کاربر عادی"),
		("student", "دانش‌آموز"),
		("teacher", "معلم"),
		("admin", "مدیر سایت"),
	]

	role = models.CharField(
		max_length=10,
		choices=ROLE_CHOICES,
		default="normal",
		verbose_name="نقش کاربر"
	)

	phone = models.CharField(
		max_length=15,
		blank=True,
		verbose_name="شماره تلفن"
	)

	def __str__(self):
		return self.username