from django.urls import path
from . import views

urlpatterns = [
    path('profile/', views.get_profile, name='profile'),
    path('tasks/', views.get_tasks, name='tasks'),
    path('tasks/add/', views.add_task, name='add_task'),
]
