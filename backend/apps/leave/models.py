"""
Leave application model.

Leave types supported (see spec):
  - adoption
  - advance_earned
  - casual
  - earned
  - flexi
  - lwp
  - sick
"""

from datetime import datetime
from mongoengine import (
    Document,
    StringField, DateTimeField, FloatField, IntField,
    ListField,
)


LEAVE_TYPES = [
    'adoption', 'advance_earned', 'casual', 'earned',
    'flexi', 'lwp', 'sick',
]
LEAVE_STATUSES = ['pending', 'approved', 'rejected', 'cancelled']


class LeaveApplication(Document):
    emp_id     = StringField(required=True)
    leave_type = StringField(required=True, choices=LEAVE_TYPES)
    start_date = DateTimeField(required=True)
    end_date   = DateTimeField(required=True)
    num_days   = FloatField(required=True)  # float so half-days count as 0.5

    reason             = StringField(required=True)
    day_type           = StringField(default='')   # 'full day' / 'half day'
    half_period        = StringField(default='')   # '1st half' / '2nd half'
    subcategory        = StringField(default='')   # sick sub-category / adv leave
    date_of_adoption   = DateTimeField()           # adoption
    festival_category  = StringField(default='')   # flexi
    sub_reason         = StringField(default='')   # lwp
    email              = StringField(default='')   # lwp

    document_urls = ListField(StringField())

    status            = StringField(default='pending', choices=LEAVE_STATUSES)
    rejection_reason  = StringField(default='')
    applied_on        = DateTimeField(default=datetime.utcnow)
    updated_on        = DateTimeField(default=datetime.utcnow)

    meta = {'collection': 'leave_applications'}

    def to_dict(self):
        return {
            'id':         str(self.id),
            'emp_id':     self.emp_id,
            'leave_type': self.leave_type,
            'start_date': self.start_date.strftime('%Y-%m-%d'),
            'end_date':   self.end_date.strftime('%Y-%m-%d'),
            'num_days':   self.num_days,
            'reason':     self.reason,
            'day_type':         self.day_type or '',
            'half_period':      self.half_period or '',
            'subcategory':      self.subcategory or '',
            'date_of_adoption': self.date_of_adoption.strftime('%Y-%m-%d') if self.date_of_adoption else '',
            'festival_category': self.festival_category or '',
            'sub_reason':       self.sub_reason or '',
            'email':            self.email or '',
            'document_urls':    list(self.document_urls or []),
            'status':           self.status,
            'rejection_reason': self.rejection_reason,
            'applied_on':       self.applied_on.isoformat() if self.applied_on else None,
        }
