from django.urls import path
from .views import (
    CampaignWizardStep1,
    CampaignWizardStep2,
    CampaignWizardStep3,
    CampaignWizardComplete,
    SampleExcelDownloadView,
    CandidateExcelUploadView,
    # CampaignListView,
    StartTestView,
    CampaignDetailView,
    CandidateResultDetailView,
)

app_name = "hiring"

urlpatterns = [
    # path("", CampaignListView.as_view(), name="list"),
    path("create/", CampaignWizardStep1.as_view(), name="create-step1"),
    path("create/assessment/", CampaignWizardStep2.as_view(), name="create-step2"),
    path("create/candidates/", CampaignWizardStep3.as_view(), name="create-step3"),
    path("create/done/", CampaignWizardComplete.as_view(), name="create-complete"),

    path("sample-excel/", SampleExcelDownloadView.as_view(), name="sample-excel"),

        
    path("upload-excel/", CandidateExcelUploadView.as_view(), name="upload-excel"),

    path("candidate/start/<int:cc_id>/", StartTestView.as_view(), name="start-test"),

    path("campaign/<int:pk>/", CampaignDetailView.as_view(), name="campaign-detail"),


    path(
    "campaign/<int:campaign_id>/candidate/<int:cc_id>/result/",
    CandidateResultDetailView.as_view(),
    name="candidate-result",
)
    
]

from . import views

urlpatterns += [
    # path('candidate/start/<int:cc_id>/', views.StartTestView.as_view(), name='candidate-start'),
    path('candidate/take/<int:cc_id>/<int:qno>/', views.TakeQuestionView.as_view(), name='candidate-take-question'),
    path('candidate/submit/<int:cc_id>/', views.SubmitTestView.as_view(), name='candidate-submit'),
    path('candidate/complete/<int:cc_id>/', views.TestCompleteView.as_view(), name='candidate-complete'),

    path(
    "campaign/<int:campaign_id>/export/",
    views.ExportCampaignExcelView.as_view(),
    name="campaign-export"
),

path("candidate/instructions/<int:cc_id>/", 
     views.CandidateInstructionView.as_view(), 
     name="candidate-instructions"),




]