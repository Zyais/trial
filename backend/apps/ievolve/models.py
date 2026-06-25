from mongoengine import (
    Document, EmbeddedDocument, IntField,
    StringField, EmailField, DateTimeField,
    DictField, ListField, EmbeddedDocumentField, ReferenceField,
    FloatField, BooleanField,
)
from datetime import datetime

# ====================== CHOICES ======================
PROVIDER_CHOICES = (
    ('Internal', 'Internal'),
    ('Udemy', 'Udemy'),
    ('Coursera', 'Coursera'),
    ('LinkedIn_Learning', 'LinkedIn Learning'),
    ('Pluralsight', 'Pluralsight'),
    ('AWS', 'AWS'),
    ('Microsoft', 'Microsoft'),
    ('Google', 'Google'),
    ('Other', 'Other'),
)

CONTENT_TYPE_CHOICES = (
    ('web_based', 'Web Based Training'),
    ('video', 'Video'),
    ('quiz', 'Quiz'),
    ('reading', 'Reading'),
    ('scorm', 'SCORM'),
    ('external_link', 'External Link'),
    ('assessment', 'Assessment'),
)


# ====================== CORE MODELS ======================

class UserProfile(Document):
    """Main dashboard profile linked with Employee"""
    employee = ReferenceField('employees.Employee', required=True, unique=True, reverse_delete_rule=CASCADE)
    
    level = StringField(required=True, max_length=100)
    learning_points = IntField(default=0)
    total_courses = IntField(default=0)
    total_competencies = IntField(default=0)
    total_certifications = IntField(default=0)
    learning_hours_last_90_days = IntField(default=0)  
    compliance_status = BooleanField(default=True)
    pending_mandatory = IntField(default=0)
    
    meta = {
        'collection': 'user_profiles',
        'indexes': ['employee', 'level']
    }

    # def to_dict(self):
    #     return {
    #         "employee_id": self.employee.emp_id if self.employee else None,
    #         "employee_name": self.employee.name if self.employee else None,
    #         "level": self.level,
    #         "learning_points": self.learning_points,
    #         "total_courses": self.total_courses,
    #         "total_competencies": self.total_competencies,
    #         "total_certifications": self.total_certifications,
    #         "learning_hours_last_90_days": self.learning_hours_last_90_days,
    #         "compliance_status": self.compliance_status,
    #         "pending_mandatory": self.pending_mandatory,
    #     }
    def to_dict(self):
        return {
            "employee_id": str(self.employee.id) if self.employee else None,
            "employee_code": self.employee.emp_id if self.employee else None,
            "employee_name": self.employee.name if self.employee else None,
            "level": self.level,
            "learning_points": self.learning_points,
            "total_courses": self.total_courses,
            "total_competencies": self.total_competencies,
            "total_certifications": self.total_certifications,
            "learning_hours_last_90_days": self.learning_hours_last_90_days,
            "compliance_status": self.compliance_status,
            "pending_mandatory": self.pending_mandatory,
        }



class Competency(Document):
    external_id  = StringField(unique=True, sparse=True)
    name = StringField(required=True, unique=True, max_length=255)
    level = StringField(required=True, unique=True, max_length=255)
    description = StringField()
    category = StringField(max_length=100)
    provider = StringField(choices=PROVIDER_CHOICES, default='Internal')

    meta = {'collection': 'competencies'}

    def to_dict(self):
        return {
            "external_id": self.external_id ,
            "name": self.name,
            "level": self.level,
            "description": self.description,
            "category": self.category,
        }


class Course(Document):
    course_id  = StringField(unique=True, sparse=True)
    title = StringField(required=True, max_length=500)
    course_category  = StringField(unique=True, sparse=True)
    description = StringField()
    duration = FloatField(default=0)
    rating = FloatField(default=0)
    rating_count = IntField(default=0)
    points = IntField(default=10)   
    is_mandatory = BooleanField(default=False)
    completion_count = IntField(default=0)
    content_type = StringField(choices=CONTENT_TYPE_CHOICES, default='web_based')

    meta = {
        'collection': 'courses',
    }

    def to_dict(self):
        return {
            "course_id": self.course_id ,
            "title": self.title,
            "course_category": self.course_category,
            "description": self.description,
            "duration": self.duration,
            "provider": self.provider,
            "rating": self.rating,
            "rating_count": self.rating_count,
            "points": self.points,
            "is_mandatory": self.is_mandatory,
            "completion_count": self.completion_count,
            "content_type": self.content_type,
        }


class CourseModule(Document):
    course = ReferenceField(Course, required=True, reverse_delete_rule=CASCADE)
    title = StringField(required=True, max_length=300)
    language = StringField(default="English")
    topics_covered = StringField(blank=True)
    order = IntField(required=True, default=1)  
    mastery_score = FloatField(default=0)
    achieved_score = FloatField(default=0)
    status = StringField(choices=['not_started', 'in_progress', 'completed'], default='not_started')


    meta = {
        'collection': 'course_modules',
        'indexes': [('course', 'order')],
        'ordering': ['order']
    }

    def to_dict(self):
        return {
            "course_id": str(self.course.id) if self.course else None,
            "title": self.title,
            "language": self.language,
            "topics_covered": self.topics_covered,
            "order": self.order,
            "mastery_score": self.mastery_score, 
            "achieved_score": self.achieved_score, 
            "status": self.status,
        }


class UserCourse(Document):
    employee = ReferenceField('employees.Employee', required=True)
    course = ReferenceField(Course, required=True, reverse_delete_rule=CASCASDE)
    status = StringField(choices=['not_started', 'in_progress', 'completed'], default='not_started')
    progress_percentage = IntField(default=0)
    score = FloatField(default=0)
    grade = StringField(default='NA')
    started_at = DateTimeField()
    completed_at = DateTimeField(blank=True, null=True)

    meta = {
        'collection': 'user_course',
        'indexes': [('employee', 'course')],
        'unique_key': ['employee', 'course']
    }

    def to_dict(self):
        return {
            "employee_id": str(self.employee.id) if self.employee else None,
            "course_id": str(self.course.id) if self.course else None,
            "course": self.course.to_dict() if self.course else None,
            "status": self.status,
            "progress_percentage": self.progress_percentage,
            "score": self.score,
            "grade": self.grade,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
        }

class Certification(Document):
    external_id = StringField(unique=True, sparse=True)
    title = StringField(required=True, max_length=500)
    vendor = StringField(required=True)
    description = StringField()
    points = IntField(default=50)
    is_reimbursable = BooleanField(default=True)
    is_external = BooleanField(default=True)

    meta = {'collection': 'certifications'}

    def to_dict(self):
        return {
            "external_id": self.external_id,
            "title": self.title,
            "vendor": self.vendor,
            "points": self.points,
        }

class UserCertification(Document):
    employee = ReferenceField('employees.Employee', required=True)
    certification = ReferenceField(Certification, required=True)
    status = StringField(choices=['not_started', 'in_progress', 'passed', 'failed'], default='not_started')
    score = FloatField(blank=True, null=True)

    meta = {
        'collection': 'user_certifications',
        'indexes': [('employee', 'certification')]
    }

    def to_dict(self):
        return {
            "certification": self.certification.to_dict() if self.certification else None,
            "status": self.status,
            "score": self.score,
        }


class UserCompetency(Document):
    employee = ReferenceField('employees.Employee', required=True)
    competency = ReferenceField(Competency, required=True)
    proficiency_level = IntField(default=1, min_value=1, max_value=5)
    meta = {
        'collection': 'user_competencies',
        'indexes': [('employee', 'competency')]
    }

    def to_dict(self):
        return {
            "competency": self.competency.to_dict() if self.competency else None,
            "proficiency_level": self.proficiency_level,
        }

class MandatoryTrainingAssignment(Document):
    course = ReferenceField(Course, required=True)
    assigned_to = ListField(ReferenceField('employees.Employee'))
    due_date = DateTimeField()
    is_active = BooleanField(default=True)

    meta = {'collection': 'mandatory_training_assignments'}

    def to_dict(self):
        return {
            "course": self.course.to_dict() if self.course else None,
            "assigned_to": [
                        {
                            "id": str(emp.id),
                            "emp_code": emp.emp_id,
                            "name": emp.name
                        }
                        for emp in self.assigned_to if emp
                    ],
            "due_date": self.due_date.isoformat() if self.due_date else None,
            "is_active": self.is_active,
        }