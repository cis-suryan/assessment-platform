# from django.db import models
# from candidates.models import Candidate
# from assessments.models import Assessment, Question, Choice


# class CandidateAssessment(models.Model):
#     candidate = models.ForeignKey(Candidate, on_delete=models.CASCADE)
#     assessment = models.ForeignKey(Assessment, on_delete=models.CASCADE)
#     assigned_at = models.DateTimeField(auto_now_add=True)

#     # Test configuration
#     duration_minutes = models.IntegerField(default=30)
#     started = models.BooleanField(default=False)
#     completed = models.BooleanField(default=False)

#     def __str__(self):
#         return f"{self.candidate.name} - {self.assessment.title}"


# class Submission(models.Model):
#     candidate_assessment = models.ForeignKey(CandidateAssessment, on_delete=models.CASCADE)
#     submitted_at = models.DateTimeField(auto_now_add=True)
#     score = models.FloatField(default=0)


# class Answer(models.Model):
#     submission = models.ForeignKey(Submission, on_delete=models.CASCADE)
#     question = models.ForeignKey(Question, on_delete=models.CASCADE)
#     selected_choice = models.ForeignKey(Choice, on_delete=models.SET_NULL, null=True)
#     marked_for_review = models.BooleanField(default=False)
