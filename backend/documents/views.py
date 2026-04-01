from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from documents.models import Chunk, Document
from documents.serializers import ChunkSerializer, DocumentSerializer
from documents.services import ingest_document


class DocumentViewSet(viewsets.ModelViewSet):
    queryset = Document.objects.all().order_by("-uploaded_at")
    serializer_class = DocumentSerializer

    @action(detail=True, methods=["post"], url_path="ingest")
    def ingest(self, request, pk=None):
        chunk_count = ingest_document(pk)
        return Response({"document_id": int(pk), "chunk_count": chunk_count})

    @action(detail=True, methods=["get"], url_path="chunks")
    def chunks(self, request, pk=None):
        chunk_qs = Chunk.objects.filter(document_id=pk)
        serializer = ChunkSerializer(chunk_qs, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
