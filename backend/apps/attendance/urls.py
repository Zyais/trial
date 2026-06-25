from django.urls import path
from . import views

urlpatterns = [
    path("month/",          views.get_month,         name="attendance_month"),
    path("fill/",           views.fill_attendance,   name="attendance_fill"),
    path("fill-week/",      views.fill_week,         name="attendance_fill_week"),
    path("allowed-dates/",  views.allowed_dates,     name="allowed_dates"),
    path("ai-chat/",        views.ai_timesheet_chat, name="attendance_ai_chat"),
]
