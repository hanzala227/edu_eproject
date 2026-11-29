"""
EduPredict - Role-Based Access Control (RBAC) Enforcement Middleware
Guarantees route-level authorization across Admin, Teacher, Student, and Analyst portals.
"""

from django.shortcuts import redirect
from django.contrib import messages


class RoleSecurityMiddleware:
    """
    Middleware that intercepts every request and validates the user's role
    against protected URL path prefixes.
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        path = request.path

        # Whitelist public auth and static endpoints
        public_prefixes = [
            '/auth/',
            '/login/',
            '/logout/',
            '/static/',
            '/media/',
            '/favicon.ico',
        ]
        if any(path.startswith(prefix) for prefix in public_prefixes):
            return self.get_response(request)

        # Allow root path (handles redirection by root_redirect)
        if path == '/':
            return self.get_response(request)

        user = request.session.get('user')
        if not user:
            messages.warning(request, "Please sign in to access the portal.")
            return redirect('login')

        user_role = user.get('role', 'student')

        # Super Admin can access all portals and endpoints
        if user_role == 'admin':
            return self.get_response(request)

        # 1. Admin Portal routes (STRICTLY Admin Only)
        if path.startswith('/admin/') or path.startswith('/dashboard/'):
            messages.error(request, f"Access Denied: The Administrator portal is restricted. Redirected to your authorized workspace.")
            return self._redirect_to_role_home(user_role)

        # 2. Teacher Portal routes (Teacher or Admin)
        if path.startswith('/teacher/') and user_role != 'teacher':
            messages.error(request, f"Access Denied: The Faculty portal is restricted to academic instructors.")
            return self._redirect_to_role_home(user_role)

        # 3. Analyst Portal routes (Analyst or Admin)
        if path.startswith('/analyst/') and user_role != 'analyst':
            messages.error(request, f"Access Denied: The Data Analyst portal is restricted to institutional research staff.")
            return self._redirect_to_role_home(user_role)

        # 4. Student Portal routes (Student or Admin)
        if path.startswith('/student/') and user_role != 'student':
            messages.error(request, f"Access Denied: The Student portal is restricted to enrolled learners.")
            return self._redirect_to_role_home(user_role)

        return self.get_response(request)

    def _redirect_to_role_home(self, role):
        if role == 'teacher':
            return redirect('teacher_dashboard')
        elif role == 'analyst':
            return redirect('analyst_dashboard')
        elif role == 'student':
            return redirect('student_dashboard')
        return redirect('admin_dashboard')
