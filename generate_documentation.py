import os
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def set_cell_background(cell, hex_color):
    """Sets background color of a table cell."""
    shading_xml = f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>'
    cell._tc.get_or_add_tcPr().append(parse_xml(shading_xml))

def set_cell_margins(cell, top=120, bottom=120, left=150, right=150):
    """Sets cell padding in dxa (1 pt = 20 dxa)."""
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def set_table_borders(table, color="D1D5DB", sz="4", val="single"):
    """Sets clean hairline borders on table."""
    tblPr = table._tbl.tblPr
    borders_xml = f'''
    <w:tblBorders {nsdecls("w")}>
        <w:top w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>
        <w:bottom w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>
        <w:left w:val="none"/>
        <w:right w:val="none"/>
        <w:insideH w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>
        <w:insideV w:val="none"/>
    </w:tblBorders>
    '''
    tblPr.append(parse_xml(borders_xml))

def add_callout(doc, text, title="KEY SYSTEM HIGHLIGHT", border_color="4F46E5", bg_color="F8FAFC"):
    """Adds a modern executive callout box."""
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    
    cell = tbl.cell(0, 0)
    cell.width = Inches(6.5)
    set_cell_background(cell, bg_color)
    set_cell_margins(cell, top=140, bottom=140, left=200, right=160)
    
    # Left border only
    tcPr = cell._tc.get_or_add_tcPr()
    borders_xml = f'''
    <w:tcBorders {nsdecls("w")}>
        <w:left w:val="single" w:sz="24" w:space="0" w:color="{border_color}"/>
        <w:top w:val="none"/>
        <w:bottom w:val="none"/>
        <w:right w:val="none"/>
    </w:tcBorders>
    '''
    tcPr.append(parse_xml(borders_xml))
    
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(2)
    run_title = p.add_run(f"■ {title}\n")
    run_title.font.name = "Arial"
    run_title.font.size = Pt(9.5)
    run_title.font.bold = True
    run_title.font.color.rgb = RGBColor(79, 70, 229)
    
    run_text = p.add_run(text)
    run_text.font.name = "Arial"
    run_text.font.size = Pt(9.5)
    run_text.font.color.rgb = RGBColor(51, 65, 85)
    
    p_after = doc.add_paragraph()
    p_after.paragraph_format.space_before = Pt(0)
    p_after.paragraph_format.space_after = Pt(6)

def add_image_figure(doc, img_path, caption, width=Inches(6.2)):
    """Inserts a screenshot with clean frame and caption."""
    if os.path.exists(img_path):
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(8)
        p_img.paragraph_format.space_after = Pt(3)
        run = p_img.add_run()
        run.add_picture(img_path, width=width)
        
        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_before = Pt(2)
        p_cap.paragraph_format.space_after = Pt(12)
        run_cap = p_cap.add_run(f"Figure: {caption}")
        run_cap.font.name = "Arial"
        run_cap.font.size = Pt(8.5)
        run_cap.font.italic = True
        run_cap.font.color.rgb = RGBColor(100, 116, 139)
    else:
        p = doc.add_paragraph(f"[Screenshot: {caption}]")
        p.runs[0].font.italic = True

def build_word_document():
    doc = Document()
    
    # Page setup - 0.8 inch margins for executive look
    for section in doc.sections:
        section.top_margin = Inches(0.8)
        section.bottom_margin = Inches(0.8)
        section.left_margin = Inches(0.8)
        section.right_margin = Inches(0.8)
        
        # Header and Footer
        header = section.header
        hp = header.paragraphs[0]
        hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        hrun = hp.add_run("EduPredict AI • Enterprise Predictive Platform Documentation")
        hrun.font.name = "Arial"
        hrun.font.size = Pt(8)
        hrun.font.color.rgb = RGBColor(148, 163, 184)
        
        footer = section.footer
        fp = footer.paragraphs[0]
        fp.alignment = WD_ALIGN_PARAGRAPH.LEFT
        frun = fp.add_run("System User Guide & Operational Manual  |  Aptech eProject Edition")
        frun.font.name = "Arial"
        frun.font.size = Pt(8)
        frun.font.color.rgb = RGBColor(148, 163, 184)

    # --------------------------------------------------------------------------
    # DOCUMENT HEADER / COVER BANNER
    # --------------------------------------------------------------------------
    title_p = doc.add_paragraph()
    title_p.paragraph_format.space_before = Pt(10)
    title_p.paragraph_format.space_after = Pt(2)
    run_sub = title_p.add_run("ENTERPRISE INTELLIGENCE SYSTEM ARCHITECTURE & USER MANUAL\n")
    run_sub.font.name = "Arial"
    run_sub.font.size = Pt(10)
    run_sub.font.bold = True
    run_sub.font.color.rgb = RGBColor(79, 70, 229)
    
    run_title = title_p.add_run("EduPredict AI — Predictive Retention & Analytics Platform")
    run_title.font.name = "Arial"
    run_title.font.size = Pt(22)
    run_title.font.bold = True
    run_title.font.color.rgb = RGBColor(15, 23, 42)

    meta_p = doc.add_paragraph()
    meta_p.paragraph_format.space_before = Pt(2)
    meta_p.paragraph_format.space_after = Pt(14)
    run_meta = meta_p.add_run("Comprehensive Technical Documentation, Algorithmic Framework & End-User Operating Manual")
    run_meta.font.name = "Arial"
    run_meta.font.size = Pt(11)
    run_meta.font.color.rgb = RGBColor(71, 85, 105)

    add_callout(doc, 
        "EduPredict AI bridges institutional Big Data telemetry with real-time predictive machine learning, "
        "allowing academic institutions to detect at-risk students up to an entire semester before critical academic "
        "failure or voluntary dropouts take place.", 
        title="SYSTEM EXECUTIVE SUMMARY")

    # --------------------------------------------------------------------------
    # TEAM MEMBERS TABLE (Strictly Student ID & Student Name only, 4 rows)
    # --------------------------------------------------------------------------
    h1 = doc.add_paragraph()
    h1.paragraph_format.space_before = Pt(12)
    h1.paragraph_format.space_after = Pt(4)
    r = h1.add_run("1. Project Team Members")
    r.font.name = "Arial"
    r.font.size = Pt(14)
    r.font.bold = True
    r.font.color.rgb = RGBColor(15, 23, 42)

    p_team_intro = doc.add_paragraph("The following team members are enrolled in the project group. Details can be updated in the table below:")
    p_team_intro.paragraph_format.space_after = Pt(6)
    p_team_intro.runs[0].font.size = Pt(10)
    p_team_intro.runs[0].font.color.rgb = RGBColor(71, 85, 105)

    team_tbl = doc.add_table(rows=5, cols=2)
    team_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    team_tbl.autofit = False
    set_table_borders(team_tbl, color="CBD5E1", sz="6")

    col_widths = [Inches(2.5), Inches(4.0)]
    headers = ["Student ID", "Student Name"]
    
    # Header Row
    for idx, heading in enumerate(headers):
        cell = team_tbl.cell(0, idx)
        cell.width = col_widths[idx]
        set_cell_background(cell, "0F172A")
        set_cell_margins(cell, top=140, bottom=140, left=160, right=160)
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        run = p.add_run(heading)
        run.font.name = "Arial"
        run.font.size = Pt(10)
        run.font.bold = True
        run.font.color.rgb = RGBColor(255, 255, 255)

    # 4 Data Rows (ID & Name only)
    sample_members = [
        ("STU-2023-0001", "Muhammad Hanzala"),
        ("STU-2023-0002", "Team Member 2"),
        ("STU-2023-0003", "Team Member 3"),
        ("STU-2023-0004", "Team Member 4")
    ]
    for r_idx, (m_id, m_name) in enumerate(sample_members, start=1):
        bg = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate([m_id, m_name]):
            cell = team_tbl.cell(r_idx, c_idx)
            cell.width = col_widths[c_idx]
            set_cell_background(cell, bg)
            set_cell_margins(cell, top=120, bottom=120, left=160, right=160)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            run = p.add_run(val)
            run.font.name = "Arial"
            run.font.size = Pt(9.5)
            if c_idx == 0:
                run.font.bold = True
                run.font.color.rgb = RGBColor(79, 70, 229)
            else:
                run.font.color.rgb = RGBColor(30, 41, 59)

    doc.add_paragraph().paragraph_format.space_after = Pt(10)

    # --------------------------------------------------------------------------
    # SECTION 2: PROBLEM STATEMENT & HOW EDUPREDICT SOLVES IT
    # --------------------------------------------------------------------------
    h2 = doc.add_paragraph()
    h2.paragraph_format.space_before = Pt(14)
    h2.paragraph_format.space_after = Pt(4)
    r = h2.add_run("2. Problem Definition & The EduPredict Solution")
    r.font.name = "Arial"
    r.font.size = Pt(14)
    r.font.bold = True
    r.font.color.rgb = RGBColor(15, 23, 42)

    p_prob = doc.add_paragraph()
    p_prob.paragraph_format.space_after = Pt(6)
    r = p_prob.add_run(
        "2.1 The Critical Institutional Challenge\n"
        "In modern higher education, student attrition and academic failure typically manifest after a prolonged, "
        "unnoticed decline in engagement. Traditional institutional workflows suffer from severe structural blind spots:\n"
    )
    r.font.size = Pt(10)
    r.font.color.rgb = RGBColor(51, 65, 85)

    bullet_points_prob = [
        ("Lagging Indicators: ", "Traditional gradebooks only capture failure after Midterms or Final Exams, when recovery is mathematically impossible for the student."),
        ("Data Fragmentation: ", "Class attendance, LMS login cadence, laboratory submissions, and fee records reside in disparate software systems that never communicate."),
        ("Counseling Disconnect: ", "Student advising desks receive support tickets reactively after a student has already stopped attending classes."),
        ("Curriculum Capacity Imbalances: ", "Department chairs struggle to forecast how many sections of prerequisite courses must be offered in subsequent semesters.")
    ]
    for b_title, b_desc in bullet_points_prob:
        bp = doc.add_paragraph(style='List Bullet')
        bp.paragraph_format.space_after = Pt(3)
        rt = bp.add_run(b_title)
        rt.font.bold = True
        rt.font.size = Pt(9.5)
        rt.font.color.rgb = RGBColor(15, 23, 42)
        rd = bp.add_run(b_desc)
        rd.font.size = Pt(9.5)
        rd.font.color.rgb = RGBColor(71, 85, 105)

    p_sol = doc.add_paragraph()
    p_sol.paragraph_format.space_before = Pt(6)
    p_sol.paragraph_format.space_after = Pt(6)
    r = p_sol.add_run(
        "2.2 How EduPredict AI Resolves the Crisis\n"
        "EduPredict AI establishes an automated, closed-loop intelligence architecture that converts passive institutional "
        "data into proactive intervention workflows:"
    )
    r.font.size = Pt(10)
    r.font.color.rgb = RGBColor(51, 65, 85)

    bullet_points_sol = [
        ("High-Capacity ML Engine (93.05% ROC-AUC): ", "Trained on 100,000+ Apache Parquet feature vectors, our Histogram-based Gradient Boosting model identifies at-risk trends weeks ahead of time."),
        ("Multi-Tier Role Architecture: ", "Dedicated portals designed specifically for Administrators, Faculty Members, Enrolled Students, and Research Analysts."),
        ("Automated Early Warning Feed: ", "Algorithmic triggers instantly notify faculty when attendance dips below 75% or when continuous assessment performance triggers a critical trajectory alert."),
        ("Integrated Advising Support Desk: ", "Enrolled learners can schedule 1-on-1 counseling slots and submit support tickets directly, seamlessly routed to instructors with zero delays.")
    ]
    for b_title, b_desc in bullet_points_sol:
        bp = doc.add_paragraph(style='List Bullet')
        bp.paragraph_format.space_after = Pt(3)
        rt = bp.add_run(b_title)
        rt.font.bold = True
        rt.font.size = Pt(9.5)
        rt.font.color.rgb = RGBColor(79, 70, 229)
        rd = bp.add_run(b_desc)
        rd.font.size = Pt(9.5)
        rd.font.color.rgb = RGBColor(71, 85, 105)

    # --------------------------------------------------------------------------
    # SECTION 3: SYSTEM ARCHITECTURE & DATABASE DESIGN
    # --------------------------------------------------------------------------
    h3 = doc.add_paragraph()
    h3.paragraph_format.space_before = Pt(14)
    h3.paragraph_format.space_after = Pt(4)
    r = h3.add_run("3. System Architecture & Dual-Database Paradigm")
    r.font.name = "Arial"
    r.font.size = Pt(14)
    r.font.bold = True
    r.font.color.rgb = RGBColor(15, 23, 42)

    p_arch = doc.add_paragraph(
        "EduPredict utilizes an enterprise-grade dual-database architecture. "
        "Django handles session validation and relational framework integrity, while MongoDB Atlas hosts the "
        "unstructured high-volume telemetry collections, enabling sub-millisecond document lookups:"
    )
    p_arch.paragraph_format.space_after = Pt(6)
    p_arch.runs[0].font.size = Pt(10)
    p_arch.runs[0].font.color.rgb = RGBColor(51, 65, 85)

    db_tbl = doc.add_table(rows=7, cols=3)
    db_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    db_tbl.autofit = False
    set_table_borders(db_tbl, color="CBD5E1", sz="6")

    db_col_widths = [Inches(1.8), Inches(2.2), Inches(2.5)]
    db_headers = ["Collection Name", "Storage Purpose", "Key Document Fields"]
    
    for idx, heading in enumerate(db_headers):
        cell = db_tbl.cell(0, idx)
        cell.width = db_col_widths[idx]
        set_cell_background(cell, "0F172A")
        set_cell_margins(cell, top=120, bottom=120, left=140, right=140)
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        run = p.add_run(heading)
        run.font.bold = True
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor(255, 255, 255)

    db_data = [
        ("users", "RBAC Auth & Credentials", "username, password (pbkdf2), role, email, student_id"),
        ("students", "Student Master Directory", "student_id, full_name, cgpa, attendance_rate, risk_tier"),
        ("academic_records", "Coursework & Exams", "course_code, quiz_score, midterm_score, final_score, grade"),
        ("attendance", "Classroom Telemetry", "course_code, total_classes, attended_classes, percentage"),
        ("predictions", "ML Inference Engine", "student_id, dropout_prob, predicted_next_cgpa, risk_level"),
        ("feedback", "Support & Advising Desk", "ticket_id, student_id, category, subject, message, status")
    ]
    for r_idx, row_vals in enumerate(db_data, start=1):
        bg = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row_vals):
            cell = db_tbl.cell(r_idx, c_idx)
            cell.width = db_col_widths[c_idx]
            set_cell_background(cell, bg)
            set_cell_margins(cell, top=100, bottom=100, left=140, right=140)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            run = p.add_run(val)
            run.font.size = Pt(8.5)
            if c_idx == 0:
                run.font.bold = True
                run.font.color.rgb = RGBColor(79, 70, 229)
            else:
                run.font.color.rgb = RGBColor(51, 65, 85)

    doc.add_paragraph().paragraph_format.space_after = Pt(10)

    # --------------------------------------------------------------------------
    # SECTION 4: VISUAL USER GUIDE & APPLICATION INTERFACES (SCREENSHOTS)
    # --------------------------------------------------------------------------
    h4 = doc.add_paragraph()
    h4.paragraph_format.space_before = Pt(14)
    h4.paragraph_format.space_after = Pt(4)
    r = h4.add_run("4. Comprehensive Operational User Guide & Portal Walkthrough")
    r.font.name = "Arial"
    r.font.size = Pt(14)
    r.font.bold = True
    r.font.color.rgb = RGBColor(15, 23, 42)

    p_walkthrough = doc.add_paragraph(
        "This section provides visual walkthroughs and operational guidance for each role within the EduPredict ecosystem, "
        "supported by real-time screenshots captured directly from the live platform."
    )
    p_walkthrough.paragraph_format.space_after = Pt(8)
    p_walkthrough.runs[0].font.size = Pt(10)
    p_walkthrough.runs[0].font.color.rgb = RGBColor(51, 65, 85)

    # 4.1 ACCESS CONTROL & LOGIN GATEWAY
    h4_1 = doc.add_paragraph()
    h4_1.paragraph_format.space_before = Pt(10)
    h4_1.paragraph_format.space_after = Pt(3)
    r = h4_1.add_run("4.1 Unified Access Control & Portal Gateway")
    r.font.size = Pt(12)
    r.font.bold = True
    r.font.color.rgb = RGBColor(30, 41, 59)

    doc.add_paragraph(
        "The login portal (/login/) enforces cryptographic PBKDF2 authentication against the MongoDB Atlas cluster. "
        "Upon authentication, the RoleSecurityMiddleware intercepts the request and automatically routes the user "
        "to their authorized workspace (Administrator, Faculty, Student, or Data Analyst)."
    ).runs[0].font.size = Pt(9.5)

    add_image_figure(doc, "docs_screenshots/01_login.png", "Unified Access Control & Demo Quick-Login Gateway (/login/)")

    # 4.2 ADMINISTRATOR PORTAL: EXECUTIVE DASHBOARD & INGESTION
    h4_2 = doc.add_paragraph()
    h4_2.paragraph_format.space_before = Pt(12)
    h4_2.paragraph_format.space_after = Pt(3)
    r = h4_2.add_run("4.2 Administrator Portal: Executive Command & Batch ETL Ingestion")
    r.font.size = Pt(12)
    r.font.bold = True
    r.font.color.rgb = RGBColor(30, 41, 59)

    doc.add_paragraph(
        "The Administrator Portal serves as the primary cockpit for academic institutional leadership. "
        "The Executive Overview provides high-level macro retention metrics, historical dropout rates, and department capacity trends. "
        "Administrators can synchronize machine learning model weights with a single click."
    ).runs[0].font.size = Pt(9.5)

    add_image_figure(doc, "docs_screenshots/02_admin_dashboard.png", "Executive Command Center & Real-Time Macro Retention Dashboard (/dashboard/)")

    doc.add_paragraph(
        "The ETL Data Pipeline interface (/admin/ingestion/) allows administrative teams to upload standardized institutional "
        "CSV files. Uploads are parsed in batches, validated against CGPA and Attendance constraints, written into MongoDB Atlas "
        "via PyMongo bulk operations, and immediately re-inferred through the HistGradientBoosting ML pipeline."
    ).runs[0].font.size = Pt(9.5)

    add_image_figure(doc, "docs_screenshots/03_admin_ingestion.png", "ETL Data Ingestion Pipeline & Bulk Machine Learning Re-Inference (/admin/ingestion/)")

    # 4.3 TEACHER PORTAL: CLASSROOM OVERVIEW & EARLY WARNING DESK
    h4_3 = doc.add_paragraph()
    h4_3.paragraph_format.space_before = Pt(12)
    h4_3.paragraph_format.space_after = Pt(3)
    r = h4_3.add_run("4.3 Faculty & Academic Advisor Portal: Early Warnings & Interventions")
    r.font.size = Pt(12)
    r.font.bold = True
    r.font.color.rgb = RGBColor(30, 41, 59)

    doc.add_paragraph(
        "Faculty members have access to the Classroom Overview (/teacher/dashboard/), which displays active sections, "
        "enrolled student rosters, and real-time continuous assessment distributions across quizzes, midterms, and lab assignments."
    ).runs[0].font.size = Pt(9.5)

    add_image_figure(doc, "docs_screenshots/04_teacher_dashboard.png", "Faculty Classroom Overview & Course Performance Analytics (/teacher/dashboard/)")

    doc.add_paragraph(
        "The At-Risk Predictions directory (/teacher/predictions/) highlights students identified by the predictive model "
        "as vulnerable to failure or dropping out. Color-coded risk badges (Critical, High, Medium, Low) allow instructors "
        "to schedule targeted advising interventions before semester examinations take place."
    ).runs[0].font.size = Pt(9.5)

    add_image_figure(doc, "docs_screenshots/05_teacher_predictions.png", "Machine Learning Early Warning & Student Risk Directory (/teacher/predictions/)")

    doc.add_paragraph(
        "To ensure faculty do not need to scroll through dense alert streams, Student Advising & Counseling Tickets reside "
        "on a dedicated desk view (/teacher/tickets/). Instructors can search by student ID, filter by status, review student queries, "
        "and mark cases as resolved with immediate live database feedback."
    ).runs[0].font.size = Pt(9.5)

    add_image_figure(doc, "docs_screenshots/06_teacher_tickets.png", "Dedicated Student Advising & Counseling Ticket Resolution Desk (/teacher/tickets/)")

    # 4.4 STUDENT PORTAL: DASHBOARD & ATTENDANCE SIMULATOR
    h4_4 = doc.add_paragraph()
    h4_4.paragraph_format.space_before = Pt(12)
    h4_4.paragraph_format.space_after = Pt(3)
    r = h4_4.add_run("4.4 Student Empowerment Portal: Personal Progress & Attendance Simulator")
    r.font.size = Pt(12)
    r.font.bold = True
    r.font.color.rgb = RGBColor(30, 41, 59)

    doc.add_paragraph(
        "The Student Portal presents a distraction-free, encouraging interface. "
        "The Personal Dashboard (/student/dashboard/) displays current CGPA, credit completion progress bars, upcoming assignment "
        "deadlines with interactive task completion toggles, and today's chronological class schedule."
    ).runs[0].font.size = Pt(9.5)

    add_image_figure(doc, "docs_screenshots/07_student_dashboard.png", "Student Personal Progress Dashboard, GPA Telemetry & Daily Schedule (/student/dashboard/)")

    doc.add_paragraph(
        "The Subject-Wise Attendance Tracker (/student/attendance/) features an innovative 'What-If Simulator'. "
        "Students can simulate missing future lectures (+1 Miss Sim) to understand exactly how their attendance percentage "
        "would be affected and how many safe leaves remain before dropping below the mandatory 75% examination eligibility threshold."
    ).runs[0].font.size = Pt(9.5)

    add_image_figure(doc, "docs_screenshots/08_student_attendance.png", "Subject-Wise Attendance Tracker & Interactive '+1 Miss' What-If Simulator (/student/attendance/)")

    # --------------------------------------------------------------------------
    # SECTION 5: CROSS-PLATFORM DEPLOYMENT MANUAL
    # --------------------------------------------------------------------------
    h5 = doc.add_paragraph()
    h5.paragraph_format.space_before = Pt(14)
    h5.paragraph_format.space_after = Pt(4)
    r = h5.add_run("5. Cross-Platform Deployment & Troubleshooting Manual")
    r.font.name = "Arial"
    r.font.size = Pt(14)
    r.font.bold = True
    r.font.color.rgb = RGBColor(15, 23, 42)

    doc.add_paragraph(
        "To ensure seamless deployment across institutional lab PCs without dependency or compilation errors, "
        "EduPredict includes dedicated one-click automation scripts and portable configuration templates."
    ).runs[0].font.size = Pt(10)

    add_callout(doc,
        "1. Double-click setup_windows.bat: Automatically provisions venv, upgrades pip, installs binary wheels (--prefer-binary) without requiring C++ compilers, and applies database migrations.\n"
        "2. Double-click run_windows.bat: Launches the Django server and automatically opens the browser to http://localhost:8000/login/.",
        title="ONE-CLICK WINDOWS DEPLOYMENT PROCEDURE")

    p_creds = doc.add_paragraph()
    p_creds.paragraph_format.space_before = Pt(6)
    p_creds.paragraph_format.space_after = Pt(4)
    r = p_creds.add_run("Standard Demo Credentials for Evaluation:\n")
    r.font.bold = True
    r.font.size = Pt(10)
    r.font.color.rgb = RGBColor(15, 23, 42)

    creds_tbl = doc.add_table(rows=5, cols=3)
    creds_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    creds_tbl.autofit = False
    set_table_borders(creds_tbl, color="CBD5E1", sz="6")

    c_widths = [Inches(2.0), Inches(2.2), Inches(2.3)]
    c_headers = ["Portal Role", "Username", "Password"]
    for idx, heading in enumerate(c_headers):
        cell = creds_tbl.cell(0, idx)
        cell.width = c_widths[idx]
        set_cell_background(cell, "0F172A")
        set_cell_margins(cell, top=100, bottom=100, left=140, right=140)
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        run = p.add_run(heading)
        run.font.bold = True
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor(255, 255, 255)

    accounts = [
        ("Administrator", "admin", "admin123"),
        ("Faculty / Teacher", "prof_ahmad", "password123"),
        ("Enrolled Student", "student_ali", "student123"),
        ("Data Analyst", "analyst_sarah", "analyst123")
    ]
    for r_idx, (role, u, pw) in enumerate(accounts, start=1):
        bg = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate([role, u, pw]):
            cell = creds_tbl.cell(r_idx, c_idx)
            cell.width = c_widths[c_idx]
            set_cell_background(cell, bg)
            set_cell_margins(cell, top=90, bottom=90, left=140, right=140)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            run = p.add_run(val)
            run.font.size = Pt(9)
            if c_idx == 0:
                run.font.bold = True
                run.font.color.rgb = RGBColor(79, 70, 229)
            else:
                run.font.color.rgb = RGBColor(30, 41, 59)

    doc.add_paragraph().paragraph_format.space_after = Pt(14)

    # --------------------------------------------------------------------------
    # SAVE DOCUMENT
    # --------------------------------------------------------------------------
    out_file = "EduPredict_AI_Documentation_User_Guide.docx"
    doc.save(out_file)
    print(f"Document successfully created: {out_file} ({os.path.getsize(out_file)} bytes)")

if __name__ == '__main__':
    build_word_document()
