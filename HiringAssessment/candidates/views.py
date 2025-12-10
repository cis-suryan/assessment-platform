from hiring.models import HiringCampaign, CampaignCandidate
from django.views.generic import TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin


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

        return ctx
