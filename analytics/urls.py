from django.urls import path
from analytics import (
    views,
    admin_views,
    teacher_views,
    student_views,
    analyst_views
)

urlpatterns = [
    # =========================================================================
    # 1. CORE ADMIN PORTAL
    # =========================================================================
    path('dashboard/', views.admin_dashboard_view, name='admin_dashboard'),
    path('admin/dashboard/', views.admin_dashboard_view),
    path('admin/users/', admin_views.admin_users_view, name='admin_users'),
    path('dashboard/admin/users/', admin_views.admin_users_view),
    path('admin/users/add/', admin_views.api_admin_add_user, name='api_admin_add_user'),
    path('dashboard/admin/users/add/', admin_views.api_admin_add_user),
    path('admin/users/delete/', admin_views.api_admin_delete_user, name='api_admin_delete_user'),
    path('dashboard/admin/users/delete/', admin_views.api_admin_delete_user),
    path('admin/ingestion/', admin_views.admin_ingestion_view, name='admin_ingestion'),
    path('dashboard/admin/ingestion/', admin_views.admin_ingestion_view),
    path('admin/ingestion/upload/', admin_views.api_upload_csv, name='api_upload_csv'),
    path('dashboard/admin/ingestion/upload/', admin_views.api_upload_csv),
    path('admin/ingestion/sample/', admin_views.download_sample_csv, name='download_sample_csv'),
    path('dashboard/admin/ingestion/sample/', admin_views.download_sample_csv),
    path('admin/system/', admin_views.admin_system_health_view, name='admin_system_health'),
    path('dashboard/admin/system/', admin_views.admin_system_health_view),

    # =========================================================================
    # 2. TEACHER PORTAL
    # =========================================================================
    path('teacher/dashboard/', teacher_views.teacher_dashboard_view, name='teacher_dashboard'),
    path('teacher/students/', teacher_views.teacher_students_view, name='teacher_students'),
    path('teacher/grades/update/', teacher_views.api_update_grades, name='api_update_grades'),
    path('teacher/predictions/', teacher_views.teacher_predictions_view, name='teacher_predictions'),
    path('teacher/intervene/', teacher_views.api_teacher_intervene, name='api_teacher_intervene'),
    path('teacher/alerts/', teacher_views.teacher_alerts_view, name='teacher_alerts'),
    path('teacher/tickets/', teacher_views.teacher_tickets_view, name='teacher_tickets'),
    path('teacher/alerts/resolve/', teacher_views.api_resolve_alert, name='api_resolve_alert'),
    path('teacher/tickets/resolve/', teacher_views.api_resolve_ticket, name='api_resolve_ticket'),

    # =========================================================================
    # 3. STUDENT PORTAL
    # =========================================================================
    path('student/dashboard/', student_views.student_dashboard_view, name='student_dashboard'),
    path('student/records/', student_views.student_grades_view, name='student_records'),
    path('student/attendance/', student_views.student_attendance_view, name='student_attendance'),
    path('student/support/', student_views.student_support_view, name='student_support'),
    path('student/support/submit/', student_views.api_submit_ticket, name='api_submit_ticket'),

    # =========================================================================
    # 4. ANALYST PORTAL
    # =========================================================================
    path('analyst/dashboard/', analyst_views.analyst_dashboard_view, name='analyst_dashboard'),
    path('analyst/models/', analyst_views.analyst_ml_models_view, name='analyst_models'),
    path('analyst/demand/', analyst_views.analyst_course_demand_view, name='analyst_demand'),
    path('analyst/reports/', analyst_views.analyst_reports_view, name='analyst_reports'),
    path('analyst/export/csv/', analyst_views.api_export_csv, name='api_export_csv'),

    # =========================================================================
    # 5. ASYNC APIS FOR REAL-TIME SPA DASHBOARD
    # =========================================================================
    path('api/dashboard-data/', views.api_dashboard_data, name='api_dashboard_data'),
    path('api/sync-models/', views.api_sync_models, name='api_sync_models'),
]
