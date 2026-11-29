from django import forms
from django.forms import inlineformset_factory

from .models import Quiz, Question
from classes.models import Class


class QuizForm(forms.ModelForm):
	class Meta:
		model = Quiz
		fields = [
			"title",
			"description",
			"classroom",
			"duration",
		]

		widgets = {
			"title": forms.TextInput(attrs={
				"class": "form-input",
				"placeholder": "عنوان آزمون"
			}),
			"description": forms.Textarea(attrs={
				"class": "form-input",
				"placeholder": "توضیحات آزمون",
				"rows": 4
			}),
			"classroom": forms.Select(attrs={
				"class": "form-input"
			}),
			"duration": forms.NumberInput(attrs={
				"class": "form-input",
				"placeholder": "مدت آزمون به دقیقه"
			}),
		}

	def __init__(self, *args, teacher=None, **kwargs):
		super().__init__(*args, **kwargs)

		# فقط کلاس‌های اختصاص‌یافته به همین دبیر
		self.fields["classroom"].queryset = Class.objects.filter(
			teaching_assignment__teacher=teacher
		)

		self.fields["classroom"].empty_label = "انتخاب کلاس"

from django import forms
from .models import Question, Choice


class QuestionForm(forms.ModelForm):
    option_1 = forms.CharField(
        label="گزینه اول",
        max_length=255
    )

    option_2 = forms.CharField(
        label="گزینه دوم",
        max_length=255
    )

    option_3 = forms.CharField(
        label="گزینه سوم",
        max_length=255
    )

    option_4 = forms.CharField(
        label="گزینه چهارم",
        max_length=255
    )

    correct_option = forms.ChoiceField(
        label="پاسخ صحیح",
        choices=[
            ("1", "گزینه اول"),
            ("2", "گزینه دوم"),
            ("3", "گزینه سوم"),
            ("4", "گزینه چهارم"),
        ],
        widget=forms.RadioSelect
    )

    class Meta:
        model = Question
        fields = ["text"]
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if self.instance.pk:
            choices = self.instance.choices.order_by("order")

            for number, choice in enumerate(choices, start=1):
                if number <= 4:
                    self.fields[f"option_{number}"].initial = choice.text

                    if choice.is_correct:
                        self.fields["correct_option"].initial = str(number)
	
    def save_options(self, question):
        Choice.objects.filter(
            question=question
        ).delete()

        for number in range(1, 5):
            Choice.objects.create(
                question=question,
                text=self.cleaned_data[f"option_{number}"],
                order=number,
                is_correct=(
                    str(number) == self.cleaned_data["correct_option"]
                )
            )

QuestionFormSet = inlineformset_factory(
    Quiz,
    Question,
    form=QuestionForm,
    extra=0,
    can_delete=True
)