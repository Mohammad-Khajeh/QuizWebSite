from django import forms
from django.contrib.auth import get_user_model
from django.db.models import Q

from .models import Class, ClassMembership
from accounts.models import User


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


class AssignTeacherForm(forms.Form):
	classroom = forms.ModelChoiceField(
		queryset=Class.objects.all(),
		label="انتخاب کلاس",
		empty_label="یک کلاس انتخاب کنید"
	)

	teacher = forms.ModelChoiceField(
		queryset=User.objects.filter(Q(role="teacher") | Q(role="normal")),
		label="انتخاب دبیر",
		empty_label="یک دبیر انتخاب کنید"
	)

class AddStudentsForm(forms.Form):
	students = forms.ModelMultipleChoiceField(
		queryset=User.objects.filter(
			Q(role="normal") | Q(role="student")
		),
		label="انتخاب دانش‌آموزان",
		required=True,
		widget=forms.CheckboxSelectMultiple
	)

	def __init__(self, *args, **kwargs):
		self.classroom = kwargs.pop("classroom", None)

		super().__init__(*args, **kwargs)

		if self.classroom:
			approved_students = ClassMembership.objects.filter(
				classroom=self.classroom,
				status=ClassMembership.Status.APPROVED
			).values_list("student_id", flat=True)

			self.fields["students"].queryset = User.objects.filter(
				Q(role="normal") | Q(role="student")
			).exclude(id__in=approved_students)