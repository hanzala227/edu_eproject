from functools import wraps
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.hashers import check_password, make_password
from edupredict.db import get_db, COLL_USERS


def role_required(allowed_roles):
    """
    Decorator to enforce Role-Based Access Control (RBAC) across portal views.
    - Super Administrator ('admin') has global access across all portals.
    - Other roles (teacher, student, analyst) can ONLY access routes explicitly permitted for their role.
    - Unauthorized attempts are immediately blocked and routed back to their authorized role portal.
    """
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            user = request.session.get('user')
            if not user:
                messages.warning(request, "Please sign in to access this portal.")
                return redirect('login')

            user_role = user.get('role', 'student')

            # Super admin can access everything
            if user_role == 'admin':
                return view_func(request, *args, **kwargs)

            # Non-admins must strictly be in allowed_roles
            if user_role not in allowed_roles:
                messages.error(request, f"Access restricted: Your role ({user_role.title()}) is not authorized for this resource.")
                if user_role == 'teacher':
                    return redirect('teacher_dashboard')
                elif user_role == 'student':
                    return redirect('student_dashboard')
                elif user_role == 'analyst':
                    return redirect('analyst_dashboard')
                return redirect('login')

            return view_func(request, *args, **kwargs)
        return _wrapped_view
    return decorator


def login_view(request):
    """
    Authenticates user against MongoDB Atlas `users` collection
    and routes to their respective role portal.
    """
    user = request.session.get('user')
    if user:
        role = user.get('role')
        if role == 'teacher':
            return redirect('teacher_dashboard')
        elif role == 'student':
            return redirect('student_dashboard')
        elif role == 'analyst':
            return redirect('analyst_dashboard')
        return redirect('admin_dashboard')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '').strip()

        if not username or not password:
            messages.error(request, "Please provide both your username and password.")
            return render(request, 'accounts/login.html')

        try:
            db = get_db()
            user_doc = db[COLL_USERS].find_one({'username': username})

            if user_doc and check_password(password, user_doc.get('password', '')):
                role = user_doc.get('role', 'student')
                request.session['user'] = {
                    'username': user_doc['username'],
                    'full_name': user_doc.get('full_name', username),
                    'email': user_doc.get('email', ''),
                    'role': role,
                    'department': user_doc.get('department', 'General'),
                    'student_id': user_doc.get('student_id', 'STU-2023-0001'),
                }
                messages.success(request, f"Welcome, {user_doc.get('full_name', username)}!")

                if role == 'teacher':
                    return redirect('teacher_dashboard')
                elif role == 'student':
                    return redirect('student_dashboard')
                elif role == 'analyst':
                    return redirect('analyst_dashboard')
                return redirect('admin_dashboard')
            else:
                messages.error(request, "Invalid username or password. Please verify credentials.")
        except Exception as e:
            messages.error(request, f"Database authentication error: {e}")

    return render(request, 'accounts/login.html')


def logout_view(request):
    """Clears the session and redirects to login."""
    request.session.flush()
    messages.info(request, "You have been safely signed out.")
    return redirect('login')
