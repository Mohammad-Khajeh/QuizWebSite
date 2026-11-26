from django import forms
from django.contrib.auth import get_user_model

from .models import Class

User = get_user_model()


class CreateClassForm(forms.ModelForm):
	teacher = forms.ModelChoiceField(
		queryset=User.objects.filter(role="teacher"),
		label="معلم کلاس",
		empty_label="انتخاب معلم",
		required=False
	)

	class Meta:
		model = Class
		fields = ["name", "description", "teacher"]

		labels = {
			"name": "نام کلاس",
			"description": "توضیحات",
		}

		widgets = {
			"name": forms.TextInput(attrs={
				"class": "form-input",
				"placeholder": "مثلاً ریاضی یازدهم",
			}),
			"description": forms.Textarea(attrs={
				"class": "form-input",
				"rows": 4,
				"placeholder": "توضیحات کلاس را وارد کنید...",
			}),
		}

	def __init__(self, *args, **kwargs):
		super().__init__(*args, **kwargs)

		for field in self.fields.values():
			field.widget.attrs["class"] = "form-input"