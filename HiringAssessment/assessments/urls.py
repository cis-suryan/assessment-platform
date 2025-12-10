from django.urls import path
from . import views

app_name = "assessments"

urlpatterns = [
    path("", views.AssessmentListView.as_view(), name="list"),
    path("create/", views.AssessmentCreateView.as_view(), name="create"),

    path("<int:pk>/edit/", views.AssessmentUpdateView.as_view(), name="edit"),
    path("<int:pk>/delete/", views.AssessmentDeleteView.as_view(), name="delete"),

    # path("<int:pk>/builder/", views.AssessmentBuilderView.as_view(), name="builder"),
    path("<int:pk>/builder/add/", views.AssessmentAddQuestionView.as_view(), name="add-question"),
    path("question/<int:question_id>/edit/", views.AssessmentEditQuestionView.as_view(), name="edit-question"),
    path("question/<int:question_id>/delete/", views.AssessmentDeleteQuestionView.as_view(), name="delete-question"),
    path("sample-excel/", views.AssessmentSampleExcelView.as_view(), name="sample-excel"),
    path("upload-excel/", views.AssessmentUploadExcelView.as_view(), name="upload-excel"),


]

