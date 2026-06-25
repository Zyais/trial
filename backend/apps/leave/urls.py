from django.urls import path
from . import views

urlpatterns = [
    path('ai-chat/', views.ai_leave_chat),
    path('balance/', views.leave_balance, name='leave_balance'),
    path('list/', views.list_leaves, name='list_leaves'),
    path('apply/', views.apply_leave, name='apply_leave'),
    path('cancel/<str:leave_id>/', views.cancel_leave, name='cancel_leave'),
    path('view/<str:leave_id>/', views.get_leave, name='get_leave'),
    path('filter/', views.filter_leaves, name='filter_leaves'),
    path('approve/<str:leave_id>/', views.approve_leave, name='approve_leave'),
    path('reject/<str:leave_id>/', views.reject_leave, name='reject_leave'),
]
