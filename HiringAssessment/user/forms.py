from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User

class HRSignupForm(UserCreationForm):
    class Meta:
        model = User
        fields = ['username','email','first_name','last_name']

class CandidateSignupForm(UserCreationForm):
    class Meta:
        model = User
        fields = ['username','email','first_name','last_name']
