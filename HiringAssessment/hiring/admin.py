from django.contrib import admin
from .models import HiringCampaign, CampaignAssessment, CampaignCandidate, CandidateResponse

admin.site.register(HiringCampaign)
admin.site.register(CampaignAssessment)
admin.site.register(CampaignCandidate)
admin.site.register(CandidateResponse)
