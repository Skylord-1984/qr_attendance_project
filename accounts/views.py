from django.shortcuts import render, redirect
from attendance.models import AttendanceSession
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from .decorators import role_required


@role_required('TEACHER')
def teacher_dashboard(request):
    sessions = AttendanceSession.objects.filter(
        teacher=request.user
    ).order_by('-created_at')

    return render(request, 'attendance/teacher_dashboard.html', {
        'sessions': sessions
    })


@role_required('STUDENT')
def student_dashboard(request):
    return render(request, 'dashboard.html')


@role_required('ADMIN')
def admin_dashboard(request):
    return render(request, 'dashboard.html')



@login_required(login_url='login')
def dashboard_redirect(request):

    role = request.user.role

    dashboard_urls = {
        'ADMIN': 'admin_dashboard',
        'TEACHER': 'teacher_dashboard',
        'STUDENT': 'student_dashboard',
    }

    destination = dashboard_urls.get(role)

    if destination:
        return redirect(destination)

    return HttpResponse("Invalid User Role", status=403)