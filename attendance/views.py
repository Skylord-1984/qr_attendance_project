import base64
from io import BytesIO

import qrcode
from django.shortcuts import render
from django.views.decorators.http import require_http_methods

from .models import AttendanceSession, AttendanceRecord
from .services import generate_qr_token, validate_qr_token
from django.http import JsonResponse
from django.views.decorators.http import require_GET
from django.views.decorators.cache import never_cache

from accounts.decorators import role_required
from .models import AttendanceSession
from .services import generate_qr_token


@require_GET
@never_cache
@role_required('TEACHER')
def teacher_qr_api(request, session_id):

    try:
        token = generate_qr_token(
            session_id=session_id,
            teacher=request.user
        )

        session = AttendanceSession.objects.get(
            id=session_id,
            teacher=request.user
        )

        # Build student attendance URL
        scan_url = request.build_absolute_uri(
            f"/attendance/scan/{session.id}/?token={token}"
        )

        # Generate QR image
        qr = qrcode.make(scan_url)

        buffer = BytesIO()
        qr.save(buffer, format="PNG")

        qr_image = base64.b64encode(
            buffer.getvalue()
        ).decode("utf-8")

        return JsonResponse({
            "status": "success",
            "session_id": session.id,
            "session_title": session.title,
            "qr_token": token,
            "qr_image": qr_image,
            "expires_at": session.token_expires_at.isoformat()
        })

    except AttendanceSession.DoesNotExist:
        return JsonResponse({
            "status": "error",
            "message": "Attendance session not found."
        }, status=404)

    except ValueError as error:
        return JsonResponse({
            "status": "error",
            "message": str(error)
        }, status=400)
@require_http_methods(["GET", "POST"])
@role_required('STUDENT')
def student_scan(request, session_id):

    if request.method == "GET":
        token = request.GET.get("token", "")
    else:
        token = request.POST.get("token", "")

    try:
        session = validate_qr_token(session_id, token)

        if request.method == "POST":
            record, created = AttendanceRecord.objects.get_or_create(
                session=session,
                student=request.user
            )

            if created:
                message = "Attendance marked successfully!"
            else:
                message = "Your attendance is already marked."

            return render(request, "attendance/result.html", {
                "message": message
            })

        return render(request, "attendance/scan.html", {
            "session": session,
            "token": token
        })

    except ValueError as error:
        return render(request, "attendance/result.html", {
            "message": str(error)
        }, status=400)