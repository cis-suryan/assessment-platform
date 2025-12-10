from django.db import models
from hiring.models import HiringCampaign

class Candidate(models.Model):
    hiring = models.ForeignKey(HiringCampaign, on_delete=models.CASCADE, related_name='candidates')
    name = models.CharField(max_length=255)
    email = models.EmailField()
    phone = models.CharField(max_length=50, blank=True)
    candidate_id = models.CharField(max_length=100, blank=True)
    invited = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('hiring','email')

    def __str__(self): return f"{self.name} <{self.email}>"
