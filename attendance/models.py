from django.db import models
from django.conf import settings
from django.utils import timezone


class AttendanceSession(models.Model):

    teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='attendance_sessions'
    )

    title = models.CharField(max_length=200)

    start_time = models.DateTimeField(default=timezone.now)

    end_time = models.DateTimeField()

    is_active = models.BooleanField(default=True)

    current_qr_token = models.CharField(max_length=100, blank=True)

    token_expires_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class AttendanceRecord(models.Model):

    session = models.ForeignKey(
        AttendanceSession,
        on_delete=models.CASCADE,
        related_name='attendance_records'
    )

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='attendance_records'
    )

    marked_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['session', 'student'],
                name='unique_student_attendance'
            )
        ]

    def __str__(self):
        return f"{self.student.username} - {self.session.title}"