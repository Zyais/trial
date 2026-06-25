"""
File upload endpoint.

Accepts a multipart upload, stores the file under
    MEDIA_ROOT/uploads/<emp_id>/<uuid>.<ext>
and returns a JSON list of URL strings the caller can attach to a leave
application or GHD ticket.
"""

import os
import uuid
from pathlib import Path

from django.conf import settings
from rest_framework.decorators import api_view, parser_classes
from rest_framework.parsers import MultiPartParser
from rest_framework.response import Response


def _require_auth(request):
    if not request.user or not hasattr(request.user, "emp_id"):
        return Response({"error": "Not authenticated"}, status=401)
    return None


@api_view(["POST"])
@parser_classes([MultiPartParser])
def upload_file(request):
    err = _require_auth(request)
    if err:
        return err

    files = request.FILES.getlist("file")
    if not files:
        return Response({"error": "No files provided"}, status=400)

    base = Path(settings.MEDIA_ROOT) / "uploads" / request.user.emp_id
    base.mkdir(parents=True, exist_ok=True)

    urls = []
    for f in files:
        ext = os.path.splitext(f.name)[1].lower() or ".bin"
        # whitelist some safe extensions
        if ext not in (".pdf", ".png", ".jpg", ".jpeg", ".webp", ".txt", ".doc", ".docx", ".xls", ".xlsx"):
            continue
        name = f"{uuid.uuid4().hex}{ext}"
        out_path = base / name
        with open(out_path, "wb") as out:
            for chunk in f.chunks():
                out.write(chunk)
        # URL is relative to MEDIA_URL
        urls.append(f"{settings.MEDIA_URL}uploads/{request.user.emp_id}/{name}")

    return Response({"urls": urls, "count": len(urls)})
