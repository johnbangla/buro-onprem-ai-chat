from django.contrib import admin, messages
from .models import RagUpload
from .ingest_jsonl import ingest_jsonl_to_qdrant

@admin.register(RagUpload)
class RagUploadAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "collection_key", "status", "processed_count", "created_at")
    list_filter = ("collection_key", "status", "created_at")
    search_fields = ("title", "jsonl_file")
    actions = ["ingest_selected"]

    def save_model(self, request, obj, form, change):
        if not obj.created_by:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)

    @admin.action(description="Ingest selected JSONL uploads to Qdrant")
    def ingest_selected(self, request, queryset):
        done = 0
        for upload in queryset:
            try:
                count = ingest_jsonl_to_qdrant(upload)
                messages.success(request, f"Upload {upload.id}: ingested {count} points into {upload.target_collection}")
                done += 1
            except Exception as e:
                messages.error(request, f"Upload {upload.id}: ERROR: {e}")
        if done:
            messages.info(request, f"Completed ingestion for {done} upload(s).")
