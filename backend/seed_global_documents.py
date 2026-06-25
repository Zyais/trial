"""
Ingest org-wide PDFs from `backend/global_documents/` into MongoDB so the
Documents agent can serve them to every employee.

Workflow:
  1. Drop one or more .pdf files into backend/global_documents/.
  2. Run:  python seed_global_documents.py
  3. They become available as doc_type='global' under owner '_GLOBAL'.

Filename hints (optional):
  - Anything with 'announce' / 'broadcast'        -> title "Organization Announcement"
  - Anything with 'hierarchy' / 'leadership'      -> title "Hierarchy Update"
  - Anything with 'policy' / 'update'             -> title "Policy Update"
  - Anything else                                  -> title from the filename

Year is derived from the file's modification time. Existing entries (same
file_path) are refreshed in place.
"""

import os
import sys
import django
from datetime import datetime
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "core.settings")
django.setup()

from django.conf import settings
from apps.documents.models import EmployeeDocument
from apps.agents.documents.tools import parse_pdf


GLOBAL_OWNER = "_GLOBAL"


def _title_from_name(stem: str) -> str:
    low = stem.lower()
    if "announce" in low or "broadcast" in low:
        prefix = "Organization Announcement"
    elif "hierarchy" in low or "leadership" in low:
        prefix = "Hierarchy Update"
    elif "policy" in low or "update" in low:
        prefix = "Policy Update"
    elif "circular" in low:
        prefix = "Internal Circular"
    else:
        prefix = "Organization Document"
    # Append a human-readable suffix from the filename
    pretty = stem.replace("_", " ").replace("-", " ").strip().title()
    return f"{prefix}: {pretty}" if pretty.lower() not in prefix.lower() else prefix


def _index(file_path: Path):
    parsed = parse_pdf(str(file_path))
    title = _title_from_name(file_path.stem)
    year = datetime.fromtimestamp(file_path.stat().st_mtime).year

    existing = EmployeeDocument.objects(file_path=str(file_path)).first()
    if existing:
        existing.title = title
        existing.year = year
        existing.parsed_data = parsed["parsed_data"]
        existing.raw_text = parsed["raw_text"]
        existing.uploaded_on = datetime.utcnow()
        existing.save()
        print(f"  updated  {file_path.name}  -> {title} ({year})")
        return

    doc = EmployeeDocument(
        emp_id=GLOBAL_OWNER,
        doc_type="global",
        year=year,
        month=None,
        title=title,
        file_path=str(file_path),
        parsed_data=parsed["parsed_data"],
        raw_text=parsed["raw_text"],
    )
    doc.save()
    print(f"  ingested {file_path.name}  -> {title} ({year})")


def main():
    folder = Path(settings.GLOBAL_DOCUMENTS_DIR)
    folder.mkdir(parents=True, exist_ok=True)

    pdfs = sorted(folder.glob("*.pdf"))
    if not pdfs:
        print(f"No PDFs found in {folder}. Drop your org-wide PDFs there and re-run.")
        return

    print(f"Indexing {len(pdfs)} global document(s) from {folder} ...")
    for p in pdfs:
        try:
            _index(p)
        except Exception as e:
            print(f"  FAILED   {p.name}: {e}")

    total = EmployeeDocument.objects(emp_id=GLOBAL_OWNER, doc_type="global").count()
    print(f"\nDone. Total global documents in DB: {total}")


if __name__ == "__main__":
    main()
