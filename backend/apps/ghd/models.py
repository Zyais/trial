"""
GHD (Global Helpdesk) MongoDB models.

A single Document handles both Tickets and RFCs - they share most fields.
"""

from datetime import datetime
from mongoengine import (
    Document, StringField, DateTimeField, DictField, ListField,
)

REQUEST_TYPES = ["ticket", "rfc"]
REQUEST_STATUSES = ["registered", "in_progress", "resolved", "rejected", "cancelled"]


class GHDRequest(Document):
    emp_id = StringField(required=True)

    request_type = StringField(required=True, choices=REQUEST_TYPES, default="ticket")
    ticket_no = StringField(required=True, unique=True)

    catalogue = StringField(required=True)
    catalogue_item = StringField(required=True)
    description = StringField(required=True)

    # Free-form extra fields specific to the catalogue item
    extra_fields = DictField(default=dict)
    attachments = ListField(StringField())
    document_urls = ListField(StringField())   # uploaded document URLs

    status = StringField(default="registered", choices=REQUEST_STATUSES)
    created_on = DateTimeField(default=datetime.utcnow)
    updated_on = DateTimeField(default=datetime.utcnow)

    meta = {"collection": "ghd_requests"}

    def to_dict(self):
        return {
            "id": str(self.id),
            "emp_id": self.emp_id,
            "request_type": self.request_type,
            "ticket_no": self.ticket_no,
            "catalogue": self.catalogue,
            "catalogue_item": self.catalogue_item,
            "description": self.description,
            "extra_fields": dict(self.extra_fields or {}),
            "attachments": list(self.attachments or []),
            "document_urls": list(self.document_urls or []),
            "status": self.status,
            "created_on": self.created_on.isoformat() if self.created_on else None,
            "updated_on": self.updated_on.isoformat() if self.updated_on else None,
        }
