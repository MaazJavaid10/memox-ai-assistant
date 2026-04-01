from rest_framework import serializers

from documents.models import Chunk, Document


class DocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Document
        fields = [
            "id",
            "title",
            "content",
            "source_type",
            "file_url",
            "uploaded_at",
            "processed",
        ]
        read_only_fields = ["uploaded_at", "processed"]


class ChunkSerializer(serializers.ModelSerializer):
    document_title = serializers.CharField(source="document.title", read_only=True)

    class Meta:
        model = Chunk
        fields = [
            "id",
            "document",
            "document_title",
            "content",
            "chunk_index",
            "metadata",
        ]
