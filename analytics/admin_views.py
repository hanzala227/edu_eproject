import csv
import io
import time
from datetime import datetime, timezone
from django.shortcuts import render, redirect
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.hashers import make_password

from edupredict.db import (
    get_db,
    check_mongo_connection,
    COLL_USERS,
    COLL_STUDENTS,
    COLL_ACADEMIC_RECORDS,
    COLL_ATTENDANCE,
    COLL_COURSES,
    COLL_PREDICTIONS,
    COLL_ALERTS
)
from accounts.views import role_required
from ml_engine.predictor import ml_service


# ==============================================================================
# 1. USER MANAGEMENT (RBAC CRUD)
# ==============================================================================
@role_required(['admin'])
def admin_users_view(request):
    user = request.session.get('user')
    db = get_db()
    users = list(db[COLL_USERS].find({}, {"password": 0}).sort("created_at", -1))
    for u in users:
        u['id_str'] = str(u.get('_id', ''))
        if 'created_at' in u and hasattr(u['created_at'], 'strftime'):
            u['created_at_str'] = u['created_at'].strftime("%b %d, %Y")
        else:
            u['created_at_str'] = "Recently"
    
    return render(request, "analytics/admin_user_management.html", {
        "user": user,
        "users": users,
        "total_users": len(users),
        "admin_count": sum(1 for u in users if u.get('role') == 'admin'),
        "teacher_count": sum(1 for u in users if u.get('role') == 'teacher'),
        "student_count": sum(1 for u in users if u.get('role') == 'student'),
        "analyst_count": sum(1 for u in users if u.get('role') == 'analyst'),
    })


@csrf_exempt
@role_required(['admin'])
def api_admin_add_user(request):
    """Creates a new platform user in MongoDB Atlas with hashed password."""
    if request.method != 'POST':
        return JsonResponse({"success": False, "error": "POST required"}, status=405)

    username = request.POST.get('username', '').strip()
    full_name = request.POST.get('full_name', '').strip()
    email = request.POST.get('email', '').strip()
    password = request.POST.get('password', '').strip()
    role = request.POST.get('role', 'student').strip()
    department = request.POST.get('department', 'General').strip()

    if not username or not password or not email:
        return JsonResponse({"success": False, "error": "Username, email, and password are required."}, status=400)

    db = get_db()
    if db[COLL_USERS].find_one({'username': username}):
        return JsonResponse({"success": False, "error": f"Username '{username}' already exists."}, status=400)

    user_doc = {
        "username": username,
        "full_name": full_name or username,
        "email": email,
        "password": make_password(password),
        "role": role,
        "department": department,
        "is_active": True,
        "created_at": datetime.now(timezone.utc)
    }
    db[COLL_USERS].insert_one(user_doc)
    return JsonResponse({"success": True, "message": f"User '{username}' ({role.title()}) created successfully!"})


@csrf_exempt
@role_required(['admin'])
def api_admin_delete_user(request):
    """Deletes a platform user from MongoDB Atlas."""
    if request.method != 'POST':
        return JsonResponse({"success": False, "error": "POST required"}, status=405)

    username = request.POST.get('username', '').strip()
    current_username = request.session.get('user', {}).get('username')

    if username == current_username:
        return JsonResponse({"success": False, "error": "Cannot delete your own active administrator account."}, status=400)

    db = get_db()
    res = db[COLL_USERS].delete_one({'username': username})
    if res.deleted_count > 0:
        return JsonResponse({"success": True, "message": f"User '{username}' was deleted successfully."})
    return JsonResponse({"success": False, "error": "User not found."}, status=404)


# ==============================================================================
# 2. DATA INGESTION & PIPELINE
# ==============================================================================
@role_required(['admin'])
def admin_ingestion_view(request):
    user = request.session.get('user')
    db = get_db()
    total_students = db[COLL_STUDENTS].count_documents({})
    total_records = db[COLL_ACADEMIC_RECORDS].count_documents({})
    total_attendance = db[COLL_ATTENDANCE].count_documents({})

    return render(request, "analytics/admin_data_ingestion.html", {
        "user": user,
        "stats": {
            "students": total_students,
            "academic_records": total_records,
            "attendance": total_attendance,
        }
    })


@csrf_exempt
@role_required(['admin'])
def api_upload_csv(request):
    """Parses uploaded CSV file and inserts validated records into MongoDB Atlas."""
    if request.method != 'POST' or 'file' not in request.FILES:
        return JsonResponse({"success": False, "error": "CSV file upload required."}, status=400)

    csv_file = request.FILES['file']
    dataset_type = request.POST.get('dataset_type', 'students')

    if not csv_file.name.endswith('.csv'):
        return JsonResponse({"success": False, "error": "Invalid format. Only .csv files are supported."}, status=400)

    try:
        decoded_file = csv_file.read().decode('utf-8-sig')
        io_string = io.StringIO(decoded_file)
        reader = csv.DictReader(io_string)
        rows = list(reader)

        if not rows:
            return JsonResponse({"success": False, "error": "The uploaded CSV file is empty."}, status=400)

        db = get_db()
        inserted_count = 0

        if dataset_type == 'students':
            docs = []
            for r in rows:
                s_id = r.get('student_id', f"STU-{int(time.time()*1000)%1000000:06d}")
                docs.append({
                    "student_id": s_id,
                    "full_name": r.get('full_name', 'New Student'),
                    "gender": r.get('gender', 'Other'),
                    "department": r.get('department', 'Computer Science'),
                    "program": r.get('program', 'BSCS'),
                    "current_semester": int(r.get('semester', r.get('current_semester', 1))),
                    "cgpa": float(r.get('cgpa', 3.0)),
                    "attendance_rate": float(r.get('attendance_rate', 80.0)),
                    "lms_engagement_score": int(r.get('lms_engagement_score', 70)),
                    "risk_tier": r.get('risk_tier', 'Low'),
                    "status": "enrolled",
                    "created_at": datetime.now(timezone.utc)
                })
            if docs:
                db[COLL_STUDENTS].insert_many(docs)
                inserted_count = len(docs)

        elif dataset_type == 'academic_records':
            docs = []
            for r in rows:
                docs.append({
                    "student_id": r.get('student_id', 'STU-2023-0001'),
                    "course_code": r.get('course_code', 'CS101'),
                    "course_name": r.get('course_name', 'General Course'),
                    "semester": int(r.get('semester', 1)),
                    "quiz_score": float(r.get('quiz_score', 75)),
                    "assignment_score": float(r.get('assignment_score', 75)),
                    "midterm_score": float(r.get('midterm_score', 70)),
                    "final_score": float(r.get('final_score', 75)),
                    "total_score": float(r.get('total_score', 75)),
                    "letter_grade": r.get('letter_grade', 'B'),
                    "grade_point": float(r.get('grade_point', 3.0)),
                    "recorded_at": datetime.now(timezone.utc)
                })
            if docs:
                db[COLL_ACADEMIC_RECORDS].insert_many(docs)
                inserted_count = len(docs)

        # Trigger automatic ML inference sync after ingestion
        try:
            ml_service.sync_all_predictions_to_mongodb()
        except Exception:
            pass

        return JsonResponse({
            "success": True,
            "message": f"Successfully ingested {inserted_count} records into MongoDB collection '{dataset_type}'!"
        })

    except Exception as e:
        return JsonResponse({"success": False, "error": f"Failed to parse CSV: {str(e)}"}, status=500)


def download_sample_csv(request):
    """Provides a downloadable sample template CSV for students dataset."""
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="sample_students_ingestion.csv"'

    writer = csv.writer(response)
    writer.writerow(['student_id', 'full_name', 'gender', 'department', 'program', 'semester', 'cgpa', 'attendance_rate', 'lms_engagement_score'])
    writer.writerow(['STU-2026-9001', 'Zayd Farooq', 'Male', 'Computer Science', 'BSCS', '3', '3.45', '88.5', '82'])
    writer.writerow(['STU-2026-9002', 'Areeba Noor', 'Female', 'Data Science', 'BSDS', '2', '2.15', '62.0', '41'])
    return response


# ==============================================================================
# 3. SYSTEM HEALTH & ML MONITORING
# ==============================================================================
@role_required(['admin'])
def admin_system_health_view(request):
    user = request.session.get('user')
    db = get_db()

    # Ping latency test
    t0 = time.time()
    ping_ok, ping_msg = check_mongo_connection()
    latency_ms = round((time.time() - t0) * 1000, 1)

    collections_stats = []
    total_docs = 0
    for col in sorted(db.list_collection_names()):
        cnt = db[col].count_documents({})
        total_docs += cnt
        collections_stats.append({
            "name": col,
            "count": cnt,
            "status": "Healthy" if cnt > 0 else "Empty"
        })

    # ML Metadata
    meta = {}
    try:
        import json
        with open("ml_engine/saved_models/model_metadata.json") as f:
            meta = json.load(f)
    except Exception:
        pass

    return render(request, "analytics/admin_system_health.html", {
        "user": user,
        "health": {
            "ping_ok": ping_ok,
            "ping_msg": ping_msg,
            "latency_ms": latency_ms,
            "db_name": db.name,
            "total_collections": len(collections_stats),
            "total_documents": total_docs,
        },
        "collections": collections_stats,
        "ml_meta": meta
    })
