from django.db import models


class Document(models.Model):
    SOURCE_TYPES = [
        ("faq", "FAQ"),
        ("pricing", "Pricing"),
        ("policy", "Policy"),
        ("spec", "Spec"),
        ("other", "Other"),
    ]

    title = models.CharField(max_length=255)
    content = models.TextField()
    source_type = models.CharField(max_length=30, choices=SOURCE_TYPES, default="other")
    file_url = models.URLField(blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    processed = models.BooleanField(default=False)

    def __str__(self) -> str:
        return self.title


class Chunk(models.Model):
    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name="chunks")
    content = models.TextField()
    embedding = models.JSONField(default=list)
    chunk_index = models.PositiveIntegerField()
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["document_id", "chunk_index"]

    def __str__(self) -> str:
        return f"{self.document_id}:{self.chunk_index}"
