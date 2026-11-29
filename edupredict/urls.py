from django.contrib import admin
from django.urls import path, include
from django.shortcuts import redirect

def root_redirect(request):
    user = request.session.get('user')
    if not user:
        return redirect('login')
    role = user.get('role', 'admin')
    if role == 'teacher':
        return redirect('teacher_dashboard')
    elif role == 'student':
        return redirect('student_dashboard')
    elif role == 'analyst':
        return redirect('analyst_dashboard')
    return redirect('admin_dashboard')

urlpatterns = [
    path('admin-django/', admin.site.urls),
    path('', root_redirect, name='root'),
    path('auth/', include('accounts.urls')),
    path('', include('accounts.urls')),
    path('', include('analytics.urls')),
]

handler404 = 'analytics.views.custom_404_view'

