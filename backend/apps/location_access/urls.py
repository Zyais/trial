from django.urls import path
from . import views

urlpatterns = [
    path("locations/",            views.list_locations,  name="loc_list_locations"),
    path("requests/",             views.list_requests,   name="loc_list_requests"),
    path("requests/create/",      views.create_request,  name="loc_create_request"),
    path("requests/<str:req_id>/revoke/", views.revoke_request, name="loc_revoke_request"),
    path("ai-chat/",              views.ai_location_chat, name="loc_ai_chat"),
]
