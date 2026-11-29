from datetime import datetime, timezone
from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from edupredict.db import (
    get_db,
    COLL_STUDENTS,
    COLL_COURSES,
    COLL_ACADEMIC_RECORDS,
    COLL_ATTENDANCE,
    COLL_PREDICTIONS,
    COLL_ALERTS,
    COLL_FEEDBACK
)
from accounts.views import role_required


@role_required(['teacher', 'admin'])
def teacher_dashboard_view(request):
    user = request.session.get('user', {})
    db = get_db()
    teacher_name = user.get('full_name', 'Dr. Ahmad Khan')
    dept = user.get('department', 'Computer Science')

    # Courses assigned
    courses = list(db[COLL_COURSES].find({"$or": [{"assigned_faculty": teacher_name}, {"department": dept}]}))
    course_codes = [c["course_code"] for c in courses]

    # Total students in these courses
    records = list(db[COLL_ACADEMIC_RECORDS].find({"course_code": {"$in": course_codes}}))
    enrolled_student_ids = list(set([r["student_id"] for r in records]))
    
    # Class metrics
    students = list(db[COLL_STUDENTS].find({"student_id": {"$in": enrolled_student_ids}}))
    avg_gpa = round(sum(s.get("cgpa", 3.0) for s in students) / len(students), 2) if students else 3.10
    avg_att = round(sum(s.get("attendance_rate", 80.0) for s in students) / len(students), 1) if students else 82.0

    # At-risk students
    at_risk = list(db[COLL_PREDICTIONS].find({
        "student_id": {"$in": enrolled_student_ids},
        "risk_level": {"$in": ["Critical", "High"]}
    }))

    # Recent Alerts
    alerts = list(db[COLL_ALERTS].find({
        "$or": [{"target_roles": "teacher"}, {"target_roles": "admin"}]
    }).sort("created_at", -1).limit(6))

    return render(request, "analytics/teacher_dashboard.html", {
        "user": user,
        "courses": courses,
        "metrics": {
            "total_courses": len(courses),
            "total_students": len(students),
            "avg_gpa": avg_gpa,
            "avg_attendance": avg_att,
            "at_risk_count": len(at_risk),
            "alerts_count": len(alerts),
        },
        "at_risk_students": at_risk[:6],
        "alerts": alerts
    })


@role_required(['teacher', 'admin'])
def teacher_students_view(request):
    user = request.session.get('user', {})
    db = get_db()
    dept = user.get('department', 'Computer Science')

    # Get academic grade records
    records = list(db[COLL_ACADEMIC_RECORDS].find().sort("recorded_at", -1).limit(60))
    students_map = {s["student_id"]: s for s in db[COLL_STUDENTS].find()}
    
    for r in records:
        s_info = students_map.get(r.get("student_id"), {})
        r["student_name"] = s_info.get("full_name", "Student")
        r["department"] = s_info.get("department", dept)

    return render(request, "analytics/teacher_students_list.html", {
        "user": user,
        "records": records,
        "total_records": len(records)
    })


@csrf_exempt
@role_required(['teacher', 'admin'])
def api_update_grades(request):
    """Updates quiz, assignment, midterm, final scores for a student in MongoDB."""
    if request.method != 'POST':
        return JsonResponse({"success": False, "error": "POST required"}, status=405)

    student_id = request.POST.get('student_id')
    course_code = request.POST.get('course_code')
    
    try:
        quiz = float(request.POST.get('quiz_score', 0))
        assign = float(request.POST.get('assignment_score', 0))
        mid = float(request.POST.get('midterm_score', 0))
        final = float(request.POST.get('final_score', 0))
        total = round((quiz * 0.15) + (assign * 0.15) + (mid * 0.30) + (final * 0.40), 1)

        if total >= 85: letter, gp = "A", 4.0
        elif total >= 80: letter, gp = "A-", 3.7
        elif total >= 75: letter, gp = "B+", 3.3
        elif total >= 70: letter, gp = "B", 3.0
        elif total >= 60: letter, gp = "C", 2.0
        elif total >= 50: letter, gp = "D", 1.0
        else: letter, gp = "F", 0.0

        db = get_db()
        db[COLL_ACADEMIC_RECORDS].update_one(
            {"student_id": student_id, "course_code": course_code},
            {"$set": {
                "quiz_score": quiz,
                "assignment_score": assign,
                "midterm_score": mid,
                "final_score": final,
                "total_score": total,
                "letter_grade": letter,
                "grade_point": gp,
                "updated_at": datetime.now(timezone.utc)
            }},
            upsert=True
        )

        return JsonResponse({
            "success": True,
            "message": f"Scores updated for {student_id}! Calculated Total: {total}% (Grade: {letter}, GP: {gp})",
            "total_score": total,
            "letter_grade": letter,
            "grade_point": gp
        })
    except Exception as e:
        return JsonResponse({"success": False, "error": str(e)}, status=400)


@role_required(['teacher', 'admin'])
def teacher_predictions_view(request):
    user = request.session.get('user', {})
    db = get_db()
    predictions = list(db[COLL_PREDICTIONS].find().sort("dropout_probability", -1).limit(40))
    students_map = {s["student_id"]: s for s in db[COLL_STUDENTS].find()}

    for p in predictions:
        s_info = students_map.get(p.get("student_id"), {})
        p["program"] = s_info.get("program", "BSCS")
        p["semester"] = s_info.get("current_semester", 3)
        p["attendance_rate"] = s_info.get("attendance_rate", 75.0)
        p["cgpa"] = s_info.get("cgpa", 2.8)
        p["prob_pct"] = int(p.get("dropout_probability", 0.1) * 100)

    return render(request, "analytics/teacher_at_risk_predictions.html", {
        "user": user,
        "predictions": predictions
    })


@csrf_exempt
@role_required(['teacher', 'admin'])
def api_teacher_intervene(request):
    """Dispatches intervention action for an at-risk student."""
    if request.method != 'POST':
        return JsonResponse({"success": False, "error": "POST required"}, status=405)

    student_id = request.POST.get('student_id')
    note = request.POST.get('note', 'Academic counseling recommended.')

    db = get_db()
    student = db[COLL_STUDENTS].find_one({"student_id": student_id})
    s_name = student.get("full_name", student_id) if student else student_id

    # Insert notification into alerts collection
    alert_doc = {
        "student_id": student_id,
        "student_name": s_name,
        "alert_type": "FACULTY_INTERVENTION",
        "severity": "info",
        "message": f"Faculty intervention recorded: {note}",
        "target_roles": ["student", "analyst", "admin"],
        "is_resolved": False,
        "created_at": datetime.now(timezone.utc)
    }
    db[COLL_ALERTS].insert_one(alert_doc)
    return JsonResponse({"success": True, "message": f"Intervention successfully dispatched for {s_name} ({student_id})."})


@role_required(['teacher', 'admin'])
def teacher_alerts_view(request):
    user = request.session.get('user', {})
    db = get_db()
    alerts = list(db[COLL_ALERTS].find().sort("created_at", -1))
    return render(request, "analytics/teacher_alerts.html", {
        "user": user,
        "alerts": alerts,
        "critical_count": sum(1 for a in alerts if a.get("severity") == "critical"),
        "warning_count": sum(1 for a in alerts if a.get("severity") == "warning"),
    })


@role_required(['teacher', 'admin'])
def teacher_tickets_view(request):
    """
    Dedicated view for Faculty & Counselors to manage Student Advising & Support Tickets.
    """
    user = request.session.get('user', {})
    db = get_db()
    tickets = list(db[COLL_FEEDBACK].find().sort("created_at", -1))
    for t in tickets:
        if 'created_at' in t and hasattr(t['created_at'], 'strftime'):
            t['created_at_str'] = t['created_at'].strftime("%b %d, %Y")
        else:
            t['created_at_str'] = "Recently"

    open_count = sum(1 for t in tickets if t.get("status") != "resolved")
    resolved_count = sum(1 for t in tickets if t.get("status") == "resolved")

    return render(request, "analytics/teacher_tickets.html", {
        "user": user,
        "tickets": tickets,
        "total_tickets": len(tickets),
        "open_count": open_count,
        "resolved_count": resolved_count,
    })


@csrf_exempt
@role_required(['teacher', 'admin'])
def api_resolve_ticket(request):
    """Marks a student advising ticket as resolved by faculty."""
    if request.method != 'POST':
        return JsonResponse({"success": False, "error": "POST required"}, status=405)

    ticket_id = request.POST.get('ticket_id')
    db = get_db()
    res = db[COLL_FEEDBACK].update_one(
        {"ticket_id": ticket_id},
        {"$set": {"status": "resolved", "resolved_at": datetime.now(timezone.utc)}}
    )
    if res.modified_count > 0:
        return JsonResponse({"success": True, "message": f"Support ticket #{ticket_id} marked as resolved."})
    return JsonResponse({"success": False, "error": "Ticket not found."}, status=404)



@csrf_exempt
@role_required(['teacher', 'admin', 'analyst'])
def api_resolve_alert(request):
    """Marks an early warning alert as resolved in MongoDB Atlas."""
    if request.method != 'POST':
        return JsonResponse({"success": False, "error": "POST required"}, status=405)

    student_id = request.POST.get('student_id')
    db = get_db()
    res = db[COLL_ALERTS].update_many(
        {"student_id": student_id},
        {"$set": {"is_resolved": True, "resolved_at": datetime.now(timezone.utc)}}
    )
    return JsonResponse({
        "success": True,
        "message": f"Alerts for student {student_id} marked as resolved ({res.modified_count} updated)."
    })
