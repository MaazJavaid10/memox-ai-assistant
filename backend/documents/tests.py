from django.test import TestCase

from documents.models import Document
from documents.services import chunk_text, generate_embedding, ingest_document


class IngestionTests(TestCase):
    def test_chunk_creation(self):
        doc = Document.objects.create(
            title="Pricing",
            content="40ft standard container: $3,850. 20ft: $2,100. Bulk discount starts at 10 units.",
        )
        chunks = chunk_text(doc.content, chunk_size=40, overlap=10)
        self.assertGreater(len(chunks), 0)

        count = ingest_document(doc.id)
        self.assertGreater(count, 0)
        self.assertTrue(doc.chunks.exists())

    def test_embedding_similarity(self):
        emb1 = generate_embedding("shipping container prices")
        emb2 = generate_embedding("container pricing information")
        score = sum(a * b for a, b in zip(emb1, emb2))
        self.assertGreater(score, 0.1)
from django.test import TestCase

# Create your tests here.
