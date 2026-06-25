"""
Optional helper: writes a couple of sample organization-wide PDFs into
`backend/global_documents/` so the system works out of the box even before
the user drops their own files in.

Run once:
    python seed_global_samples.py
    python seed_global_documents.py
"""
import os, sys, django
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "core.settings")
django.setup()

from django.conf import settings


def _pdf(path: Path, title: str, lines):
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas
    from reportlab.lib.units import cm

    c = canvas.Canvas(str(path), pagesize=A4)
    width, height = A4
    c.setFont("Helvetica-Bold", 16)
    c.drawString(2 * cm, height - 2 * cm, title)
    c.setFont("Helvetica", 10)
    y = height - 3 * cm
    for line in lines:
        c.drawString(2 * cm, y, line)
        y -= 0.55 * cm
    c.save()


def main():
    folder = Path(settings.GLOBAL_DOCUMENTS_DIR)
    folder.mkdir(parents=True, exist_ok=True)

    _pdf(folder / "policy_update_wfh_2026.pdf",
         "Policy Update - Hybrid Work Mode (FY26)",
         [
            "Effective Date: 01-Apr-2026",
            "Scope: All TCS associates across India delivery centers.",
            "",
            "Updated Hybrid Mode:",
            "  - Minimum 3 working days per week from office (Tue/Wed/Thu mandatory).",
            "  - WFH permitted Mon/Fri with manager approval.",
            "  - Core hours: 11:00 AM to 4:00 PM IST.",
            "",
            "Compliance:",
            "  - Attendance tracked via badge swipes.",
            "  - Non-compliance escalated to HRBP after 2 reminders.",
            "",
            "Exceptions:",
            "  - Medical exemptions via TCS Health Portal.",
            "  - Project-critical travel approved by Delivery Head.",
            "",
            "For queries write to: policy.queries@example.com",
         ])

    _pdf(folder / "hierarchy_change_cloud_unit.pdf",
         "Organization Announcement - Cloud Unit Leadership",
         [
            "Date: 12-May-2026",
            "",
            "We are pleased to announce the following leadership changes in",
            "the TCS Cloud Business Unit, effective 01-Jun-2026:",
            "",
            "  - Krishna Mohan, VP & Global Head, TCS Cloud Business",
            "  - Anita Rao, Head of AWS Practice",
            "  - Suresh Pillai, Head of Azure Practice",
            "  - Meera Iyer, Head of GCP Practice",
            "",
            "Reporting line:",
            "  - All Cloud Practice Heads -> Krishna Mohan",
            "  - Krishna Mohan -> President, Infrastructure Services",
            "",
            "Please join us in welcoming and congratulating the team.",
         ])

    _pdf(folder / "internal_broadcast_security_awareness.pdf",
         "Internal Broadcast - Information Security Refresher",
         [
            "Date: 20-May-2026",
            "",
            "All associates are required to complete the FY26 Information",
            "Security Awareness refresher by 30-Jun-2026.",
            "",
            "Course details:",
            "  - Platform: iEvolve",
            "  - Duration: ~45 minutes",
            "  - Modules: Phishing, Data Classification, Insider Threat",
            "",
            "Non-completion impacts Ultimatix access and timesheet submission",
            "after the grace period.",
            "",
            "Help: security.awareness@example.com",
         ])

    print(f"Wrote sample global PDFs to {folder}")


if __name__ == "__main__":
    main()
