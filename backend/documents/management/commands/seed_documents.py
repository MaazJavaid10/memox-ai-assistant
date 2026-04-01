from pathlib import Path

from django.core.management.base import BaseCommand

from documents.models import Document


class Command(BaseCommand):
    help = "Load sample container sales documents from docs/sample-data"

    def handle(self, *args, **options):
        root = Path(__file__).resolve().parents[4]
        sample_dir = root / "docs" / "sample-data"
        created = 0
        for file_path in sample_dir.glob("*.md"):
            title = file_path.stem.replace("-", " ").title()
            content = file_path.read_text(encoding="utf-8")
            source_type = "other"
            if "pricing" in file_path.name:
                source_type = "pricing"
            elif "policy" in file_path.name or "delivery" in file_path.name:
                source_type = "policy"
            elif "spec" in file_path.name:
                source_type = "spec"
            elif "faq" in file_path.name:
                source_type = "faq"
            Document.objects.create(title=title, content=content, source_type=source_type)
            created += 1
        self.stdout.write(self.style.SUCCESS(f"Seeded {created} documents."))
