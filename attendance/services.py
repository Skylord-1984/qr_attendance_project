import secrets
from datetime import timedelta

from django.db import transaction
from django.utils import timezone

from .models import AttendanceSession


QR_TOKEN_VALIDITY_SECONDS = 10


@transaction.atomic
def generate_qr_token(session_id, teacher):

    session = AttendanceSession.objects.select_for_update().get(
        id=session_id,
        teacher=teacher
    )

    now = timezone.now()

    # Check whether attendance session is active
    if not session.is_active:
        raise ValueError("Attendance session is inactive.")

    # Check session time
    if now < session.start_time or now >= session.end_time:
        raise ValueError("Attendance session is not running.")

    # Generate new token if old token expired
    if (
        not session.current_qr_token
        or not session.token_expires_at
        or session.token_expires_at <= now
    ):

        session.current_qr_token = secrets.token_urlsafe(32)

        session.token_expires_at = min(
            now + timedelta(seconds=QR_TOKEN_VALIDITY_SECONDS),
            session.end_time
        )

        session.save(
            update_fields=[
                'current_qr_token',
                'token_expires_at'
            ]
        )

    return session.current_qr_token
def validate_qr_token(session_id, submitted_token):

    try:
        session = AttendanceSession.objects.get(id=session_id)
    except AttendanceSession.DoesNotExist:
        raise ValueError("Attendance session not found.")

    now = timezone.now()

    if not session.is_active:
        raise ValueError("Attendance session is inactive.")

    if now < session.start_time or now >= session.end_time:
        raise ValueError("Attendance session is not running.")

    if not session.current_qr_token:
        raise ValueError("No QR token available.")

    if not session.token_expires_at or session.token_expires_at <= now:
        raise ValueError("QR code has expired.")

    if not secrets.compare_digest(
        session.current_qr_token,
        submitted_token
    ):
        raise ValueError("Invalid QR code.")

    return session