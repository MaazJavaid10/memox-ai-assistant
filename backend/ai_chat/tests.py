from django.test import TestCase

from ai_chat.models import Lead
from ai_chat.services import classify_intent
from documents.models import Document
from documents.services import ingest_document


class AgentTests(TestCase):
    def setUp(self):
        self.doc = Document.objects.create(
            title="Delivery",
            content="We deliver containers to Texas, Oklahoma, and Louisiana in 5-10 business days.",
            source_type="policy",
        )
        ingest_document(self.doc.id)

    def test_intent_classification(self):
        self.assertEqual(classify_intent("How much is a 40ft container?"), "pricing")
        self.assertEqual(classify_intent("Do you deliver to Texas?"), "availability")
        self.assertEqual(classify_intent("I want to place an order"), "conversion")

    def test_history_model(self):
        lead = Lead.objects.create(external_id="lead-test")
        self.assertEqual(lead.turns.count(), 0)
from django.test import TestCase

# Create your tests here.
