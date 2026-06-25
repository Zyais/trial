"""
Location Access (RIGHTS) models.

Two flavours of access requests:
  - permanent: ongoing access to a preferred TCS office location
  - temporary: short-term visit access for a specific date range

Status flow:
  pending -> granted | rejected | expired
  granted can later be 'revoked' by the user.
"""

from datetime import datetime
from mongoengine import (
    Document,
    StringField, DateTimeField, BooleanField,
)


ACCESS_TYPES = ["permanent", "temporary"]
ACCESS_STATUSES = ["pending", "granted", "rejected", "revoked", "expired"]


class LocationAccessRequest(Document):
    emp_id = StringField(required=True)
    access_type = StringField(required=True, choices=ACCESS_TYPES)
    country = StringField(required=True)
    location = StringField(required=True)
    reason = StringField(default="")

    # Temporary access uses start+end; permanent uses just start (end=NA)
    start_date = DateTimeField(required=True)
    end_date = DateTimeField()

    status = StringField(default="pending", choices=ACCESS_STATUSES)
    granted_on = DateTimeField()
    revoked_on = DateTimeField()
    created_on = DateTimeField(default=datetime.utcnow)
    updated_on = DateTimeField(default=datetime.utcnow)

    meta = {"collection": "location_access_requests"}

    def to_dict(self):
        return {
            "id": str(self.id),
            "emp_id": self.emp_id,
            "access_type": self.access_type,
            "country": self.country,
            "location": self.location,
            "reason": self.reason,
            "start_date": self.start_date.strftime("%Y-%m-%d") if self.start_date else None,
            "end_date": self.end_date.strftime("%Y-%m-%d") if self.end_date else None,
            "status": self.status,
            "granted_on": self.granted_on.isoformat() if self.granted_on else None,
            "revoked_on": self.revoked_on.isoformat() if self.revoked_on else None,
            "created_on": self.created_on.isoformat() if self.created_on else None,
        }
