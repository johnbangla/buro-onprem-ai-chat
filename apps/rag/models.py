from django.db import models
from django.conf import settings
from django.contrib.auth import get_user_model

User = get_user_model()

class RagUpload(models.Model):
    COLLECTION_CHOICES = [
        ("policy", "Policy (buro_policy)"),
        ("schema", "Schema (buro_core)"),
    ]

    title = models.CharField(max_length=200, blank=True)
    collection_key = models.CharField(max_length=20, choices=COLLECTION_CHOICES, default="policy")
    jsonl_file = models.FileField(upload_to="rag_uploads/")
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, default="PENDING")  # PENDING, DONE, ERROR
    processed_count = models.IntegerField(default=0)
    last_error = models.TextField(blank=True)

    def __str__(self):
        return f"{self.title or self.jsonl_file.name} [{self.collection_key}] ({self.status})"

    @property
    def target_collection(self) -> str:
        return settings.QDRANT_COLLECTION_SCHEMA if self.collection_key == "schema" else settings.QDRANT_COLLECTION_POLICY
