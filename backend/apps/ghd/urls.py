# from django.urls import path
# from . import views

# urlpatterns = [
#     path("catalogues/",  views.get_catalogues,  name="ghd_catalogues"),
#     path("list/",        views.list_requests,   name="ghd_list"),
#     path("register/",    views.register_ticket, name="ghd_register"),
#     path("ai-chat/",     views.ai_ghd_chat,     name="ghd_ai_chat"),
# ]

from django.urls import path
from . import views

app_name = "ghd"

urlpatterns = [

    path("catalogues/", views.get_catalogues, name="catalogues"),
    path("requests/", views.list_requests, name="list_requests"),
    path("requests/<str:ticket_no>/", views.get_request_detail, name="request_detail"),
    path("requests/register/", views.register_ticket, name="register_ticket"),
    path("ai/chat/", views.ai_ghd_chat, name="ai_ghd_chat"),
    path("ai-chat/", views.ai_ghd_chat)
]