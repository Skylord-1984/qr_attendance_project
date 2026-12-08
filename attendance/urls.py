from django.urls import path
from . import views

app_name = 'attendance'

urlpatterns = [
    path(
        'teacher/session/<int:session_id>/qr/',
        views.teacher_qr_api,
        name='teacher_qr_api'
    ),

    path(
        'scan/<int:session_id>/',
        views.student_scan,
        name='student_scan'
    ),
]