from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import User


class RegisterForm(UserCreationForm):
    class Meta:
        model = User
        fields = [
            "username",
            "first_name",
            "last_name",
            "phone",
        ]

        labels = {
            "username": "نام کاربری",
            "first_name": "نام",
            "last_name": "نام خانوادگی",
            "phone": "شماره تلفن",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["password1"].label = "رمز عبور"
        self.fields["password2"].label = "تکرار رمز عبور"

        for field in self.fields.values():
            field.widget.attrs["class"] = "form-input"

    def save(self, commit=True):
        user = super().save(commit=False)

        # کاربران تازه ثبت‌نام‌شده نقش عادی دارند
        user.role = "normal"

        if commit:
            user.save()

        return user