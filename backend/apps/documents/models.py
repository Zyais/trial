"""
Document storage for the document retrieval agent.

Each Document record stores:
  - emp_id (owner)
  - doc_type ('salary' | 'insurance' | 'medical' | 'other')
  - year / month  (month is 1-12 for salary slips, optional for others)
  - title         (human-readable title shown in chat)
  - file_path     (absolute path to the PDF on disk)
  - parsed_data   (structured key/value dict extracted from the PDF)
  - raw_text      (raw text dump used for question answering)
"""

from datetime import datetime
from mongoengine import (
    Document,
    StringField,
    IntField,
    DateTimeField,
    DictField,
)


class EmployeeDocument(Document):
    emp_id = StringField(required=True)
    doc_type = StringField(
        required=True,
        choices=(
            "salary", "insurance", "medical",
            "hr_policy", "holiday_policy",
            "global",   # org-wide announcements, hierarchy changes, policy updates
            "other",
        ),
    )
    year = IntField(required=True)
    month = IntField(required=False)  # 1-12 for monthly docs; None for yearly
    title = StringField(required=True)
    file_path = StringField(required=True)
    parsed_data = DictField(default=dict)
    raw_text = StringField(default="")
    uploaded_on = DateTimeField(default=datetime.utcnow)

    meta = {
        "collection": "employee_documents",
        "indexes": ["emp_id", "doc_type", "year", "month"],
    }

    def to_dict(self):
        return {
            "id": str(self.id),
            "emp_id": self.emp_id,
            "doc_type": self.doc_type,
            "year": self.year,
            "month": self.month,
            "title": self.title,
            "parsed_data": dict(self.parsed_data) if self.parsed_data else {},
            "uploaded_on": self.uploaded_on.isoformat() if self.uploaded_on else None,
        }
