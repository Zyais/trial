"""
MongoDB models using mongoengine. Each Document maps to a Mongo collection.
"""

from datetime import datetime
from mongoengine import (
    Document, EmbeddedDocument,
    StringField, EmailField, DateTimeField,
    DictField, ListField, EmbeddedDocumentField,
    FloatField, BooleanField,
)


class Task(EmbeddedDocument):
    """A task assigned to an employee (or unassigned), used in attendance."""
    task_id = StringField(required=True)
    title = StringField(required=True)
    project = StringField(default='General')
    is_assigned = BooleanField(default=True)
    estimated_hours = FloatField(default=0.0)


class Employee(Document):
    emp_id = StringField(required=True, unique=True)
    name = StringField(required=True)
    email = EmailField(required=True, unique=True)
    password = StringField(required=True)  # bcrypt hash
    department = StringField(default='Engineering')
    designation = StringField(default='Software Engineer')
    manager_id = StringField(default=None)
    join_date = DateTimeField(default=datetime.utcnow)

    # Leave balances (days remaining)
    leave_balance = DictField(default=lambda: {
        'casual': 12,
        'sick': 12,
        'earned': 18,
        'advance_earned': 5,
        'adoption': 90,
        'lwp': 0,
    })

    tasks = ListField(EmbeddedDocumentField(Task))

    meta = {'collection': 'employees'}

    def to_safe_dict(self):
        """Return a dict safe to send to the frontend (no password)."""
        return {
            'emp_id': self.emp_id,
            'name': self.name,
            'email': self.email,
            'department': self.department,
            'designation': self.designation,
            'manager_id': self.manager_id,
            'join_date': self.join_date.isoformat() if self.join_date else None,
            'leave_balance': dict(self.leave_balance) if self.leave_balance else {},
            'tasks': [
                {
                    'task_id': t.task_id,
                    'title': t.title,
                    'project': t.project,
                    'is_assigned': t.is_assigned,
                    'estimated_hours': t.estimated_hours,
                }
                for t in (self.tasks or [])
            ],
        }
