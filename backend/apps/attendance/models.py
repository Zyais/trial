"""
Attendance models. One AttendanceEntry per (emp_id, date).
Each entry stores the hours and which tasks the time was logged against.
"""

from datetime import datetime
from mongoengine import (
    Document, EmbeddedDocument,
    StringField, DateTimeField, FloatField,
    ListField, EmbeddedDocumentField, BooleanField,
)


class TaskHour(EmbeddedDocument):
    task_id = StringField(required=True)
    title = StringField()
    is_assigned = BooleanField(default=True)
    hours = FloatField(required=True)


class AttendanceEntry(Document):
    emp_id = StringField(required=True)
    date = DateTimeField(required=True)  # date with time at 00:00 UTC
    total_hours = FloatField(default=0.0)
    task_hours = ListField(EmbeddedDocumentField(TaskHour))
    notes = StringField(default='')
    created_at = DateTimeField(default=datetime.utcnow)
    updated_at = DateTimeField(default=datetime.utcnow)

    meta = {
        'collection': 'attendance_entries',
        'indexes': [
            {'fields': ['emp_id', 'date'], 'unique': True},
        ],
    }

    def to_dict(self):
        return {
            'id': str(self.id),
            'emp_id': self.emp_id,
            'date': self.date.strftime('%Y-%m-%d') if self.date else None,
            'total_hours': self.total_hours,
            'task_hours': [
                {
                    'task_id': th.task_id,
                    'title': th.title,
                    'is_assigned': th.is_assigned,
                    'hours': th.hours,
                }
                for th in (self.task_hours or [])
            ],
            'notes': self.notes,
        }
