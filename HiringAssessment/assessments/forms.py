from django import forms
from .models import AssessmentQuestion, AssessmentOption


class AssessmentQuestionForm(forms.ModelForm):
    class Meta:
        model = AssessmentQuestion
        fields = ["text"]
        widgets = {
            "text": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 3,
                "placeholder": "Enter the question text here..."
            })
        }


class AssessmentOptionForm(forms.ModelForm):
    class Meta:
        model = AssessmentOption
        fields = ["text", "is_correct"]
        widgets = {
            "text": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Option text"
            }),
            "is_correct": forms.CheckboxInput(attrs={"class": "form-check-input"})
        }
