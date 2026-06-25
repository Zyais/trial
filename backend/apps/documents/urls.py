from django.urls import path
from . import views

urlpatterns = [
    path("ai-chat/", views.ai_documents_chat),
    path("followup/", views.document_followup, name="document_followup"),
    path("list/", views.list_documents, name="list_documents"),
    path("years/", views.list_years, name="list_years"),
    path("months/", views.list_months, name="list_months"),
    path("view/<str:doc_id>/", views.get_document, name="get_document"),
]
