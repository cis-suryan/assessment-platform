from django import forms
from .models import HiringCampaign, CampaignAssessment
from assessments.models import Assessment


class CampaignStep1Form(forms.Form):
    title = forms.CharField(max_length=255)
    description = forms.CharField(widget=forms.Textarea, required=False)
    start_date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    end_date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}), required=False)


class CampaignStep2Form(forms.Form):
    quiz = forms.ModelChoiceField(queryset=Assessment.objects.all(), required=True)
    duration_minutes = forms.IntegerField(min_value=5, initial=30)
    passing_score = forms.IntegerField(min_value=0, max_value=100, initial=40)
    shuffle_questions = forms.BooleanField(required=False)


class CandidateUploadForm(forms.Form):
    excel_file = forms.FileField()
