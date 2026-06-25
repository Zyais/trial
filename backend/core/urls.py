from django.conf import settings
from django.urls import path, include
from django.conf.urls.static import static

urlpatterns = [
    path("api/auth/",            include("apps.authentication.urls")),
    path("api/employees/",       include("apps.employees.urls")),
    path("api/attendance/",      include("apps.attendance.urls")),
    path("api/leave/",           include("apps.leave.urls")),
    path("api/ghd/",             include("apps.ghd.urls")),
    path("api/documents/",       include("apps.documents.urls")),
    path("api/location-access/", include("apps.location_access.urls")),
    path("api/agents/",          include("apps.agents.urls")),
    path("api/uploads/",         include("apps.uploads.urls")),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
