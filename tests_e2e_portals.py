import os
import django
import sys

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'edupredict.settings')
django.setup()

from django.test import Client

def run_tests():
    print("=================================================================")
    print("  EDUPREDICT AI: END-TO-END AUTOMATED VERIFICATION SUITE")
    print("=================================================================\n")

    client = Client()

    # 1. Test Unauthenticated Access Redirection
    res = client.get('/dashboard/')
    assert res.status_code == 302, f"Expected 302 redirect for unauth, got {res.status_code}"
    print("[PASS] Unauthenticated access properly redirected to login.")

    # 2. Test Admin Role & Portal Views
    print("\n--- Testing Admin Portal ---")
    login_res = client.post('/auth/login/', {'username': 'admin', 'password': 'admin123'})
    assert login_res.status_code == 302, f"Admin login failed: {login_res.status_code}"
    print("[PASS] Admin authentication successful.")

    admin_urls = [
        '/dashboard/',
        '/admin/users/',
        '/admin/ingestion/',
        '/admin/system/',
        '/api/dashboard-data/'
    ]
    for url in admin_urls:
        r = client.get(url)
        assert r.status_code == 200, f"Admin GET {url} failed with {r.status_code}"
        print(f"[PASS] GET {url} -> 200 OK")

    # Test Sample CSV Download
    sample_csv = client.get('/admin/ingestion/sample/')
    assert sample_csv.status_code == 200 and 'text/csv' in sample_csv['Content-Type']
    print("[PASS] Sample CSV download working.")

    # Test Add User & Delete User API
    add_user_res = client.post('/admin/users/add/', {
        'username': 'test_temp_user',
        'full_name': 'Test User Temporary',
        'email': 'temp@edupredict.edu',
        'role': 'student',
        'department': 'CS',
        'password': 'temppassword123'
    })
    assert add_user_res.status_code == 200, f"Add user API failed: {add_user_res.content}"
    print("[PASS] API User Provisioning verified.")

    del_user_res = client.post('/admin/users/delete/', {'username': 'test_temp_user'})
    assert del_user_res.status_code == 200, f"Delete user API failed: {del_user_res.content}"
    print("[PASS] API User Deletion verified.")

    # 3. Test Teacher Role & Portal Views
    print("\n--- Testing Teacher Portal ---")
    client.get('/auth/logout/')
    login_res = client.post('/auth/login/', {'username': 'prof_ahmad', 'password': 'teacher123'})
    assert login_res.status_code == 302, f"Teacher login failed: {login_res.status_code}"
    print("[PASS] Teacher authentication successful.")

    teacher_urls = [
        '/teacher/dashboard/',
        '/teacher/students/',
        '/teacher/predictions/',
        '/teacher/alerts/'
    ]
    for url in teacher_urls:
        r = client.get(url)
        assert r.status_code == 200, f"Teacher GET {url} failed with {r.status_code}"
        print(f"[PASS] GET {url} -> 200 OK")

    # Test Grade Update API
    grade_res = client.post('/teacher/grades/update/', {
        'student_id': 'STU-2023-0001',
        'course_code': 'CS101',
        'quiz_score': '14',
        'assignment_score': '13.5',
        'midterm_score': '27',
        'final_score': '36'
    })
    assert grade_res.status_code == 200, f"Grade update failed: {grade_res.content}"
    print(f"[PASS] Grade update API -> 200 OK: {grade_res.json().get('message')}")

    # Test Teacher Intervene API
    intervene_res = client.post('/teacher/intervene/', {
        'student_id': 'STU-2023-0001',
        'note': 'Automated test counseling dispatch.'
    })
    assert intervene_res.status_code == 200, f"Intervene API failed: {intervene_res.content}"
    print(f"[PASS] Teacher Intervene API -> 200 OK: {intervene_res.json().get('message')}")

    # Test Resolve Alert API
    resolve_res = client.post('/teacher/alerts/resolve/', {'student_id': 'STU-2023-0001'})
    assert resolve_res.status_code == 200, f"Resolve alert failed: {resolve_res.content}"
    print(f"[PASS] Resolve Alert API -> 200 OK: {resolve_res.json().get('message')}")

    # 4. Test Student Role & Portal Views
    print("\n--- Testing Student Portal ---")
    client.get('/auth/logout/')
    login_res = client.post('/auth/login/', {'username': 'student_ali', 'password': 'student123'})
    assert login_res.status_code == 302, f"Student login failed: {login_res.status_code}"
    print("[PASS] Student authentication successful.")

    student_urls = [
        '/student/dashboard/',
        '/student/records/',
        '/student/attendance/',
        '/student/support/'
    ]
    for url in student_urls:
        r = client.get(url)
        assert r.status_code == 200, f"Student GET {url} failed with {r.status_code}"
        print(f"[PASS] GET {url} -> 200 OK")

    # Test Student Support Ticket API
    ticket_res = client.post('/student/support/submit/', {
        'category': 'Academic Counseling',
        'subject': 'Test Advising Query',
        'message': 'Testing student advising submission pipeline.'
    })
    assert ticket_res.status_code == 200, f"Support ticket submission failed: {ticket_res.content}"
    print(f"[PASS] Submit Support Ticket API -> 200 OK: {ticket_res.json().get('message')}")

    # 5. Test Analyst Role & Portal Views
    print("\n--- Testing Analyst Portal ---")
    client.get('/auth/logout/')
    login_res = client.post('/auth/login/', {'username': 'analyst_sarah', 'password': 'analyst123'})
    assert login_res.status_code == 302, f"Analyst login failed: {login_res.status_code}"
    print("[PASS] Analyst authentication successful.")

    analyst_urls = [
        '/analyst/dashboard/',
        '/analyst/models/',
        '/analyst/demand/',
        '/analyst/reports/'
    ]
    for url in analyst_urls:
        r = client.get(url)
        assert r.status_code == 200, f"Analyst GET {url} failed with {r.status_code}"
        print(f"[PASS] GET {url} -> 200 OK")

    # Test CSV Exports
    export_types = ['students_predictions', 'at_risk_interventions', 'course_demand', 'academic_records']
    for exp in export_types:
        r = client.get(f'/analyst/export/csv/?type={exp}')
        assert r.status_code == 200 and 'text/csv' in r['Content-Type'], f"Export {exp} failed: {r.status_code}"
        print(f"[PASS] CSV Export '{exp}' -> 200 OK ({len(r.content)} bytes generated)")

    print("\n=================================================================")
    print("  ALL 14 PORTAL PAGES & ALL CRUD/ML APIS TESTED & PASSED (100%)")
    print("=================================================================\n")

if __name__ == '__main__':
    run_tests()
