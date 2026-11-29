import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By

def get_driver():
    options = Options()
    options.add_argument('--headless=new')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--window-size=1440,940')
    options.add_argument('--force-device-scale-factor=1.25')
    return webdriver.Chrome(options=options)

def login(driver, username, password):
    driver.get('http://127.0.0.1:8001/login/')
    time.sleep(1.5)
    u_input = driver.find_element(By.ID, 'username')
    p_input = driver.find_element(By.ID, 'password')
    u_input.clear()
    u_input.send_keys(username)
    p_input.clear()
    p_input.send_keys(password)
    driver.find_element(By.ID, 'submitBtn').click()
    time.sleep(2.5)

def capture_all():
    driver = get_driver()
    try:
        # 1. Login Page
        print("Capturing 01_login.png...")
        driver.get('http://127.0.0.1:8001/login/')
        time.sleep(2)
        driver.save_screenshot('docs_screenshots/01_login.png')

        # 2. Admin Dashboard & Ingestion
        print("Logging in as Admin...")
        login(driver, 'admin', 'admin123')
        print("Capturing 02_admin_dashboard.png...")
        driver.get('http://127.0.0.1:8001/dashboard/')
        time.sleep(4) # allow Chart.js and React to load live telemetry
        driver.save_screenshot('docs_screenshots/02_admin_dashboard.png')

        print("Capturing 03_admin_ingestion.png...")
        driver.get('http://127.0.0.1:8001/admin/ingestion/')
        time.sleep(2)
        driver.save_screenshot('docs_screenshots/03_admin_ingestion.png')

        # 3. Teacher Portal
        print("Logging in as Teacher...")
        driver.get('http://127.0.0.1:8001/logout/')
        time.sleep(1)
        login(driver, 'prof_ahmad', 'password123')
        
        print("Capturing 04_teacher_dashboard.png...")
        driver.get('http://127.0.0.1:8001/teacher/dashboard/')
        time.sleep(3)
        driver.save_screenshot('docs_screenshots/04_teacher_dashboard.png')

        print("Capturing 05_teacher_predictions.png...")
        driver.get('http://127.0.0.1:8001/teacher/predictions/')
        time.sleep(2.5)
        driver.save_screenshot('docs_screenshots/05_teacher_predictions.png')

        print("Capturing 06_teacher_tickets.png...")
        driver.get('http://127.0.0.1:8001/teacher/tickets/')
        time.sleep(2)
        driver.save_screenshot('docs_screenshots/06_teacher_tickets.png')

        # 4. Student Portal
        print("Logging in as Student...")
        driver.get('http://127.0.0.1:8001/logout/')
        time.sleep(1)
        login(driver, 'student_ali', 'student123')

        print("Capturing 07_student_dashboard.png...")
        driver.get('http://127.0.0.1:8001/student/dashboard/')
        time.sleep(3)
        driver.save_screenshot('docs_screenshots/07_student_dashboard.png')

        print("Capturing 08_student_attendance.png...")
        driver.get('http://127.0.0.1:8001/student/attendance/')
        time.sleep(2.5)
        driver.save_screenshot('docs_screenshots/08_student_attendance.png')

        print("All 8 screenshots successfully captured!")
    finally:
        driver.quit()

if __name__ == '__main__':
    capture_all()
