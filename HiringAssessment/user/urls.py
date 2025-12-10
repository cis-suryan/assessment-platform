from django.urls import path
from .views import (
    AppLoginView, AppLogoutView,
    HRSignUpView, CandidateSignUpView,
    HRDashboardView, CandidateDashboardView
)

app_name = 'user'

urlpatterns = [
    path('login/', AppLoginView.as_view(), name='login'),
    path('logout/', AppLogoutView.as_view(), name='logout'),

    path('signup/hr/', HRSignUpView.as_view(), name='signup-hr'),
    path('signup/candidate/', CandidateSignUpView.as_view(), name='signup-candidate'),

    path('hr/dashboard/', HRDashboardView.as_view(), name='hr-dashboard'),
    path('candidate/dashboard/', CandidateDashboardView.as_view(), name='candidate-dashboard'),
]
