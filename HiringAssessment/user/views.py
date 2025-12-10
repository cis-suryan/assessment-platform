from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.contrib.auth.views import LoginView, LogoutView
from django.views.generic import TemplateView, CreateView
from django.contrib.auth.mixins import LoginRequiredMixin

from .forms import HRSignupForm, CandidateSignupForm
from .models import User
from hiring.models import HiringCampaign


# -------------------------------
# LOGIN VIEW
# -------------------------------
class AppLoginView(LoginView):
    template_name = 'user/login.html'

    def get_success_url(self):
        user = self.request.user
        if user.role == 'hr':
            return reverse_lazy('user:hr-dashboard')
        return reverse_lazy('user:candidate-dashboard')


# -------------------------------
# LOGOUT VIEW
# -------------------------------
class AppLogoutView(LogoutView):
    pass


# -------------------------------
# SIGNUP VIEWS
# -------------------------------
class HRSignUpView(CreateView):
    model = User
    form_class = HRSignupForm
    template_name = 'user/signup_hr.html'
    success_url = reverse_lazy('user:login')

    def form_valid(self, form):
        user = form.save(commit=False)
        user.role = 'hr'
        user.save()
        return super().form_valid(form)


class CandidateSignUpView(CreateView):
    model = User
    form_class = CandidateSignupForm
    template_name = 'user/signup_candidate.html'
    success_url = reverse_lazy('user:login')

    def form_valid(self, form):
        user = form.save(commit=False)
        user.role = 'candidate'
        user.save()
        return super().form_valid(form)


# -------------------------------
# DASHBOARDS
# -------------------------------
# class HRDashboardView(LoginRequiredMixin, TemplateView):
#     template_name = 'user/hr_dashboard.html'

#     def dispatch(self, request, *args, **kwargs):
#         if not request.user.is_authenticated or request.user.role != 'hr':
#             return redirect('user:login')
#         return super().dispatch(request, *args, **kwargs)


# class CandidateDashboardView(LoginRequiredMixin, TemplateView):
#     template_name = 'user/candidate_dashboard.html'

#     def dispatch(self, request, *args, **kwargs):
#         if not request.user.is_authenticated or request.user.role != 'candidate':
#             return redirect('user:login')
#         return super().dispatch(request, *args, **kwargs)




from hiring.models import HiringCampaign

class HRDashboardView(LoginRequiredMixin, TemplateView):
    template_name = "user/hr_dashboard.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        
        campaigns = HiringCampaign.objects.filter(created_by=self.request.user)

        processed = []
        for c in campaigns:
            processed.append({
                "obj": c,
                "total_candidates": c.campaigncandidate_set.count(),
                "completed_candidates": c.campaigncandidate_set.filter(status="completed").count(),
            })

        ctx["campaigns"] = processed
        return ctx


from hiring.models import HiringCampaign, CampaignCandidate
from django.views.generic import TemplateView

class CandidateDashboardView(LoginRequiredMixin, TemplateView):
    template_name = "user/candidate_dashboard.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)

        candidate = self.request.user

        assignments = CampaignCandidate.objects.filter(email=candidate.email)

        pending = assignments.filter(status="pending")
        completed = assignments.filter(status="completed")

        ctx["pending"] = pending
        ctx["completed"] = completed

        # Auto-submit message
        if self.request.GET.get("auto_submitted"):
            ctx["msg"] = "⚠️ Your test was auto-submitted because you switched tabs or minimized the window."

        return ctx

