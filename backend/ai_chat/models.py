from django.db import models


class Lead(models.Model):
    external_id = models.CharField(max_length=64, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return self.external_id


class ConversationTurn(models.Model):
    ROLE_CHOICES = [("user", "User"), ("assistant", "Assistant")]

    lead = models.ForeignKey(Lead, on_delete=models.CASCADE, related_name="turns")
    role = models.CharField(max_length=16, choices=ROLE_CHOICES)
    message = models.TextField()
    response_payload = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at", "id"]
