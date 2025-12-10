from django.db import models
from django.conf import settings
from assessments.models import Assessment, AssessmentQuestion, AssessmentOption

class HiringCampaign(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="campaigns"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class CampaignAssessment(models.Model):
    campaign = models.OneToOneField(HiringCampaign, on_delete=models.CASCADE)
    quiz = models.ForeignKey(Assessment, on_delete=models.CASCADE)

    duration_minutes = models.IntegerField(default=30)
    passing_score = models.IntegerField(default=40)
    shuffle_questions = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.campaign.title} — {self.quiz.title}"


# class CampaignCandidate(models.Model):
#     campaign = models.ForeignKey(HiringCampaign, on_delete=models.CASCADE)
#     name = models.CharField(max_length=255)
#     email = models.EmailField()
#     phone = models.CharField(max_length=20, blank=True)

#     # auto-created login profile (optional)
#     user = models.OneToOneField(
#         settings.AUTH_USER_MODEL, 
#         null=True, blank=True,
#         on_delete=models.SET_NULL
#     )

#     status = models.CharField(
#         max_length=20,
#         choices=[
#             ("pending", "Pending"),
#             ("started", "Started"),
#             ("completed", "Completed"),
#         ],
#         default="pending"
#     )

#     score = models.FloatField(null=True, blank=True)

#     started_at = models.DateTimeField(null=True, blank=True)
#     completed_at = models.DateTimeField(null=True, blank=True)

#     def __str__(self):
#         return f"{self.name} ({self.email})"


class CampaignCandidate(models.Model):
    campaign = models.ForeignKey(HiringCampaign, on_delete=models.CASCADE)
    name = models.CharField(max_length=255)
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True)

    # user must NOT be unique
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True, blank=True,
        on_delete=models.SET_NULL
    )
    generated_password = models.CharField(max_length=50, blank=True)
    status = models.CharField(
        max_length=20,
        choices=[
            ("pending", "Pending"),
            ("started", "Started"),
            ("completed", "Completed"),
        ],
        default="pending"
    )

    score = models.FloatField(null=True, blank=True)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    @property
    def is_passed(self):
        if self.score is None:
            return None
        assessment = CampaignAssessment.objects.filter(campaign=self.campaign).first()
        if not assessment:
            return None
        passing = getattr(assessment, "passing_score", None)
        if passing is None:
            return None
        return self.score >= passing



# hiring/models.py (append)

from django.conf import settings

# class CandidateResponse(models.Model):
#     candidate = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
#     campaign = models.ForeignKey('HiringCampaign', on_delete=models.CASCADE)
#     question = models.ForeignKey('assessments.AssessmentQuestion', on_delete=models.CASCADE)
#     selected_option = models.ForeignKey('assessments.AssessmentOption', null=True, blank=True, on_delete=models.SET_NULL)
#     marked_for_review = models.BooleanField(default=False)
#     answered_at = models.DateTimeField(auto_now=True)

#     class Meta:
#         unique_together = ('candidate', 'campaign', 'question')
#         ordering = ['question_id']

#     def __str__(self):
#         return f"{self.candidate} | {self.campaign} | Q{self.question_id}"
    
class CandidateResponse(models.Model):
    candidate = models.ForeignKey(
        "hiring.CampaignCandidate",
        on_delete=models.CASCADE,
        related_name="responses"
    )
    campaign = models.ForeignKey(HiringCampaign, on_delete=models.CASCADE)
    question = models.ForeignKey(AssessmentQuestion, on_delete=models.CASCADE)
    selected_option = models.ForeignKey(
        AssessmentOption, null=True, blank=True,
        on_delete=models.SET_NULL
    )
    marked_for_review = models.BooleanField(default=False)

