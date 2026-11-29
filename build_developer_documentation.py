import os
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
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


def set_table_borders(table, color="E2E8F0", sz="4", val="single"):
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


def style_table_header(table, headers, widths, bg_color="0F172A"):
    """Applies consistent dark Slate header styling to any table."""
    for i, h in enumerate(headers):
        cell = table.cell(0, i)
        cell.width = widths[i]
        set_cell_background(cell, bg_color)
        set_cell_margins(cell, top=110, bottom=110, left=130, right=130)
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        run = p.add_run(h)
        run.font.name = "Arial"
        run.font.bold = True
        run.font.size = Pt(8.5)
        run.font.color.rgb = RGBColor(255, 255, 255)


def add_section_heading(doc, number_str, title_str):
    """Adds a clean section heading with an Indigo accent number."""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(4)
    r_num = p.add_run(f"{number_str}  ")
    r_num.font.name = "Arial"
    r_num.font.size = Pt(14)
    r_num.font.bold = True
    r_num.font.color.rgb = RGBColor(79, 70, 229)  # Indigo 600

    r_title = p.add_run(title_str)
    r_title.font.name = "Arial"
    r_title.font.size = Pt(14)
    r_title.font.bold = True
    r_title.font.color.rgb = RGBColor(15, 23, 42)  # Slate 900


def add_callout(doc, text, title="DEVELOPER NOTE", border_color="4F46E5", bg_color="F8FAFC", title_color=(79, 70, 229)):
    """Creates a clean left-accented callout card matching the Slate & Indigo theme."""
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False

    cell = tbl.cell(0, 0)
    cell.width = Inches(6.8)
    set_cell_background(cell, bg_color)
    set_cell_margins(cell, top=130, bottom=130, left=190, right=160)

    tcPr = cell._tc.get_or_add_tcPr()
    borders_xml = f'''
    <w:tcBorders {nsdecls("w")}>
        <w:left w:val="single" w:sz="28" w:space="0" w:color="{border_color}"/>
        <w:top w:val="none"/>
        <w:bottom w:val="none"/>
        <w:right w:val="none"/>
    </w:tcBorders>
    '''
    tcPr.append(parse_xml(borders_xml))

    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(2)
    run_title = p.add_run(f"{title}\n")
    run_title.font.name = "Arial"
    run_title.font.size = Pt(9.5)
    run_title.font.bold = True
    run_title.font.color.rgb = RGBColor(*title_color)

    run_text = p.add_run(text)
    run_text.font.name = "Arial"
    run_text.font.size = Pt(9.5)
    run_text.font.color.rgb = RGBColor(51, 65, 85)

    p_after = doc.add_paragraph()
    p_after.paragraph_format.space_before = Pt(0)
    p_after.paragraph_format.space_after = Pt(4)


def add_code_block(doc, code_text, caption="CODE REFERENCE"):
    """Adds a dark Slate 900 terminal code block with Sky Blue accent."""
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False

    cell = tbl.cell(0, 0)
    cell.width = Inches(6.8)
    set_cell_background(cell, "0F172A")  # Slate 900
    set_cell_margins(cell, top=130, bottom=130, left=170, right=170)

    tcPr = cell._tc.get_or_add_tcPr()
    borders_xml = f'''
    <w:tcBorders {nsdecls("w")}>
        <w:left w:val="single" w:sz="18" w:space="0" w:color="38BDF8"/>
        <w:top w:val="none"/>
        <w:bottom w:val="none"/>
        <w:right w:val="none"/>
    </w:tcBorders>
    '''
    tcPr.append(parse_xml(borders_xml))

    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(2)

    run_cap = p.add_run(f"# {caption}\n")
    run_cap.font.name = "Consolas"
    run_cap.font.size = Pt(8.5)
    run_cap.font.bold = True
    run_cap.font.color.rgb = RGBColor(56, 189, 248)  # Sky 400

    run_code = p.add_run(code_text)
    run_code.font.name = "Consolas"
    run_code.font.size = Pt(8.5)
    run_code.font.color.rgb = RGBColor(226, 232, 240)  # Slate 200

    p_after = doc.add_paragraph()
    p_after.paragraph_format.space_before = Pt(0)
    p_after.paragraph_format.space_after = Pt(4)


def add_screenshot_placeholder(doc, placeholder_title, suggested_dimensions="1440 x 900 px", guidelines=""):
    """Creates a clean framed placeholder box where developers can paste screenshots."""
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False

    cell = tbl.cell(0, 0)
    cell.width = Inches(6.8)
    set_cell_background(cell, "F8FAFC")  # Slate 50
    set_cell_margins(cell, top=220, bottom=220, left=190, right=190)

    tcPr = cell._tc.get_or_add_tcPr()
    borders_xml = f'''
    <w:tcBorders {nsdecls("w")}>
        <w:top w:val="dashed" w:sz="12" w:space="0" w:color="818CF8"/>
        <w:bottom w:val="dashed" w:sz="12" w:space="0" w:color="818CF8"/>
        <w:left w:val="dashed" w:sz="12" w:space="0" w:color="818CF8"/>
        <w:right w:val="dashed" w:sz="12" w:space="0" w:color="818CF8"/>
    </w:tcBorders>
    '''
    tcPr.append(parse_xml(borders_xml))

    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)

    r_tag = p.add_run("[ SCREENSHOT PLACEHOLDER ]\n")
    r_tag.font.name = "Arial"
    r_tag.font.size = Pt(9.5)
    r_tag.font.bold = True
    r_tag.font.color.rgb = RGBColor(79, 70, 229)  # Indigo 600

    r_title = p.add_run(f"{placeholder_title}\n")
    r_title.font.name = "Arial"
    r_title.font.size = Pt(11)
    r_title.font.bold = True
    r_title.font.color.rgb = RGBColor(15, 23, 42)  # Slate 900

    r_guide = p.add_run(f"Recommended Size: {suggested_dimensions}  |  Insert or paste image inside this frame\n")
    r_guide.font.name = "Arial"
    r_guide.font.size = Pt(8.5)
    r_guide.font.color.rgb = RGBColor(100, 116, 139)

    if guidelines:
        r_extra = p.add_run(f"What to capture: {guidelines}")
        r_extra.font.name = "Arial"
        r_extra.font.size = Pt(8.5)
        r_extra.font.italic = True
        r_extra.font.color.rgb = RGBColor(71, 85, 105)

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(2)
    p_cap.paragraph_format.space_after = Pt(10)
    run_cap = p_cap.add_run(f"Figure: {placeholder_title}")
    run_cap.font.name = "Arial"
    run_cap.font.size = Pt(8.5)
    run_cap.font.italic = True
    run_cap.font.color.rgb = RGBColor(148, 163, 184)


def add_bullet_item(doc, lead_in, body_text):
    """Adds a clean bullet item with an Indigo bold lead-in."""
    p = doc.add_paragraph(style='List Bullet')
    p.paragraph_format.space_after = Pt(3)
    r1 = p.add_run(lead_in)
    r1.font.name = "Arial"
    r1.font.bold = True
    r1.font.size = Pt(9)
    r1.font.color.rgb = RGBColor(79, 70, 229)

    r2 = p.add_run(body_text)
    r2.font.name = "Arial"
    r2.font.size = Pt(9)
    r2.font.color.rgb = RGBColor(51, 65, 85)


def build_developer_documentation():
    doc = Document()

    for section in doc.sections:
        section.top_margin = Inches(0.75)
        section.bottom_margin = Inches(0.75)
        section.left_margin = Inches(0.75)
        section.right_margin = Inches(0.75)

        header = section.header
        hp = header.paragraphs[0]
        hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        hrun = hp.add_run("EduPredict  |  Developer Guide & Architecture Reference")
        hrun.font.name = "Arial"
        hrun.font.size = Pt(8)
        hrun.font.color.rgb = RGBColor(148, 163, 184)

        footer = section.footer
        fp = footer.paragraphs[0]
        fp.alignment = WD_ALIGN_PARAGRAPH.LEFT
        frun = fp.add_run("System Architecture, Data Workflows & Predictive Models  -  Developer Maintenance Guide")
        frun.font.name = "Arial"
        frun.font.size = Pt(8)
        frun.font.color.rgb = RGBColor(148, 163, 184)

    # --------------------------------------------------------------------------
    # COVER HEADER
    # --------------------------------------------------------------------------
    p_pre = doc.add_paragraph()
    p_pre.paragraph_format.space_before = Pt(6)
    p_pre.paragraph_format.space_after = Pt(2)
    r_tag = p_pre.add_run("DEVELOPER DOCUMENTATION  |  ARCHITECTURE & MAINTENANCE GUIDE\n")
    r_tag.font.name = "Arial"
    r_tag.font.size = Pt(9.5)
    r_tag.font.bold = True
    r_tag.font.color.rgb = RGBColor(79, 70, 229)

    r_main = p_pre.add_run("EduPredict — Developer Guide & Technical Reference")
    r_main.font.name = "Arial"
    r_main.font.size = Pt(21)
    r_main.font.bold = True
    r_main.font.color.rgb = RGBColor(15, 23, 42)

    p_sub = doc.add_paragraph()
    p_sub.paragraph_format.space_before = Pt(2)
    p_sub.paragraph_format.space_after = Pt(10)
    r_sub = p_sub.add_run(
        "A practical guide for developers working on EduPredict. It covers how the application is wired together, "
        "how student data moves from CSV uploads into MongoDB Atlas, how the predictive models are trained and served, "
        "and how to extend the codebase safely."
    )
    r_sub.font.name = "Arial"
    r_sub.font.size = Pt(10)
    r_sub.font.color.rgb = RGBColor(71, 85, 105)

    add_callout(
        doc,
        "If you are setting up the project for the first time or picking up a module to maintain, start here. "
        "This manual explains the exact files, database collections, model pipelines, and security checks used across "
        "the platform so you can make changes without breaking existing portals.",
        title="HOW TO USE THIS GUIDE",
        border_color="4F46E5",
        bg_color="EEF2FF",
        title_color=(79, 70, 229)
    )

    # --------------------------------------------------------------------------
    # DEVELOPMENT TEAM & WORK DIVISION (4 DEVELOPERS)
    # --------------------------------------------------------------------------
    add_section_heading(doc, "0.", "Development Team & Work Division")

    p_team_intro = doc.add_paragraph(
        "Responsibilities across the EduPredict codebase are divided into four clear ownership areas. "
        "Fill in each developer's full name and student ID in the spaces below."
    )
    p_team_intro.runs[0].font.name = "Arial"
    p_team_intro.runs[0].font.size = Pt(9.5)
    p_team_intro.runs[0].font.color.rgb = RGBColor(51, 65, 85)

    team_tbl = doc.add_table(rows=5, cols=4)
    team_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    team_tbl.autofit = False
    set_table_borders(team_tbl)

    t_widths = [Inches(1.45), Inches(1.15), Inches(1.6), Inches(2.6)]
    style_table_header(team_tbl, ["Developer Name", "Student ID", "Assigned Module", "Owned Files & Responsibilities"], t_widths)

    team_rows = [
        (
            "[ Developer Name 1 ]",
            "[ Student ID 1 ]",
            "Core Architecture & Security",
            "edupredict/settings.py, middleware.py, accounts/ — RBAC route protection, session auth, CSRF handling, and deployment setup."
        ),
        (
            "[ Developer Name 2 ]",
            "[ Student ID 2 ]",
            "Database & ETL Workflows",
            "edupredict/db.py, admin_views.py — MongoDB Atlas connection pool, collection indexing, CSV/Excel ingestion, and data cleaning."
        ),
        (
            "[ Developer Name 3 ]",
            "[ Student ID 3 ]",
            "Predictive Modeling Engine",
            "ml_engine/train_models.py, predictor.py — Feature preparation, HistGradientBoosting, IsolationForest, Ridge Regression, and .joblib artifacts."
        ),
        (
            "[ Developer Name 4 ]",
            "[ Student ID 4 ]",
            "Portal UI & REST Endpoints",
            "teacher_views.py, student_views.py, analyst_views.py, templates/, global.css — Role dashboards, charts, ticket workflows, and E2E tests."
        ),
    ]
    for r_idx, (d_name, d_id, d_mod, d_resp) in enumerate(team_rows, start=1):
        bg = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate([d_name, d_id, d_mod, d_resp]):
            cell = team_tbl.cell(r_idx, c_idx)
            cell.width = t_widths[c_idx]
            set_cell_background(cell, bg)
            set_cell_margins(cell, top=95, bottom=95, left=120, right=120)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            run = p.add_run(val)
            run.font.name = "Arial"
            run.font.size = Pt(8.5)
            if c_idx in (0, 1):
                run.font.bold = True
                run.font.color.rgb = RGBColor(100, 116, 139)
            elif c_idx == 2:
                run.font.bold = True
                run.font.color.rgb = RGBColor(79, 70, 229)
            else:
                run.font.color.rgb = RGBColor(51, 65, 85)

    doc.add_paragraph().paragraph_format.space_after = Pt(4)

    # --------------------------------------------------------------------------
    # 1. SYSTEM ARCHITECTURE & COMPONENT TOPOLOGY
    # --------------------------------------------------------------------------
    add_section_heading(doc, "1.", "System Architecture & Component Topology")

    p1 = doc.add_paragraph(
        "EduPredict is structured in four separate layers so that frontend templates, security rules, "
        "predictive models, and database queries do not step on each other. Django handles routing and access control, "
        "MongoDB Atlas stores all institutional records, and scikit-learn runs predictions in-process via a shared singleton."
    )
    p1.runs[0].font.name = "Arial"
    p1.runs[0].font.size = Pt(9.5)
    p1.runs[0].font.color.rgb = RGBColor(51, 65, 85)

    arch_tbl = doc.add_table(rows=5, cols=3)
    arch_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    arch_tbl.autofit = False
    set_table_borders(arch_tbl)

    a_widths = [Inches(1.75), Inches(2.2), Inches(2.85)]
    style_table_header(arch_tbl, ["Layer", "Technology Stack", "What It Does"], a_widths)

    tier_data = [
        ("Presentation Layer", "Tailwind CSS, Django Templates, Chart.js, Lucide Icons", "Renders the four role portals (Admin, Teacher, Student, Analyst) using a single Slate & Indigo design system."),
        ("Application & Security", "Django 6 (Python 3.10 - 3.14), RoleSecurityMiddleware", "Checks session roles on every request, enforces CSRF tokens, and routes traffic to the right view controller."),
        ("Predictive Engine", "Scikit-Learn, NumPy, Pandas, Joblib, PyArrow", "Loads trained .joblib models once at startup and scores dropout risk, next-semester GPA, anomalies, and course demand."),
        ("Data Persistence", "MongoDB Atlas (PyMongo), SQLite (Django Session Cache)", "Stores student profiles, grades, attendance, predictions, and support tickets in indexed cloud collections.")
    ]
    for r_idx, (t_name, t_tech, t_desc) in enumerate(tier_data, start=1):
        bg = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate([t_name, t_tech, t_desc]):
            cell = arch_tbl.cell(r_idx, c_idx)
            cell.width = a_widths[c_idx]
            set_cell_background(cell, bg)
            set_cell_margins(cell, top=95, bottom=95, left=130, right=130)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            run = p.add_run(val)
            run.font.name = "Arial"
            run.font.size = Pt(8.5)
            if c_idx == 0:
                run.font.bold = True
                run.font.color.rgb = RGBColor(79, 70, 229)
            elif c_idx == 1:
                run.font.bold = True
                run.font.color.rgb = RGBColor(30, 41, 59)
            else:
                run.font.color.rgb = RGBColor(71, 85, 105)

    doc.add_paragraph().paragraph_format.space_after = Pt(6)

    add_screenshot_placeholder(
        doc,
        placeholder_title="System Architecture & Request Flow Diagram",
        suggested_dimensions="1440 x 800 px",
        guidelines="High-level diagram showing Browser -> RoleSecurityMiddleware -> View Controller -> Predictive Engine -> MongoDB Atlas."
    )

    p_dir = doc.add_paragraph("Where Everything Lives in the Repository:")
    p_dir.runs[0].font.name = "Arial"
    p_dir.runs[0].font.bold = True
    p_dir.runs[0].font.size = Pt(9.5)
    p_dir.runs[0].font.color.rgb = RGBColor(15, 23, 42)

    add_code_block(
        doc,
"""edu_eproject/
├── accounts/               # Login, logout, password hashing, and role decorators
├── analytics/              # Portal view controllers split by user role
│   ├── admin_views.py      # User accounts, CSV/Excel ingestion, system health
│   ├── teacher_views.py    # Class gradebook, risk alerts, student ticket desk
│   ├── student_views.py    # Student overview, attendance simulator, support form
│   └── analyst_views.py    # Cohort trends, model evaluation view, CSV exports
├── edupredict/             # Project-wide configuration and infrastructure
│   ├── db.py               # Singleton MongoDB Atlas client and collection names
│   ├── middleware.py       # RoleSecurityMiddleware for route-level access checks
│   └── settings.py         # Django settings, static paths, and session config
├── ml_engine/              # Training scripts and runtime prediction service
│   ├── predictor.py        # EduPredictMLService used by views and ETL jobs
│   ├── train_models.py     # Trains all four models from Apache Parquet data
│   └── saved_models/       # Serialized .joblib files loaded into memory
├── static/css/global.css   # Shared Slate & Indigo theme variables and utilities
├── templates/              # HTML templates grouped by role (admin, teacher, etc.)
└── requirements.txt        # Flexible version ranges for cross-machine installs""",
        caption="PROJECT DIRECTORY STRUCTURE"
    )

    # --------------------------------------------------------------------------
    # 2. DATABASE ARCHITECTURE & COLLECTION SCHEMAS
    # --------------------------------------------------------------------------
    add_section_heading(doc, "2.", "Database Architecture & Collection Schemas")

    p2 = doc.add_paragraph(
        "All MongoDB Atlas connections go through a single MongoDBManager instance in edupredict/db.py. "
        "Instead of opening a new socket on every page load, PyMongo reuses a pooled connection with TLS enabled "
        "and automatic retries. Below are the seven collections your code will read and write:"
    )
    p2.runs[0].font.name = "Arial"
    p2.runs[0].font.size = Pt(9.5)
    p2.runs[0].font.color.rgb = RGBColor(51, 65, 85)

    schema_tbl = doc.add_table(rows=8, cols=4)
    schema_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    schema_tbl.autofit = False
    set_table_borders(schema_tbl)

    s_widths = [Inches(1.4), Inches(1.25), Inches(2.35), Inches(1.8)]
    style_table_header(schema_tbl, ["Collection", "Indexed Fields", "Key Fields & Types", "Purpose"], s_widths)

    schema_data = [
        ("users", "username (unique)", "username: str, password: str (pbkdf2), role: str, email: str, student_id: str", "Login credentials and role mapping"),
        ("students", "student_id (unique)", "student_id: str, full_name: str, cgpa: float, attendance_rate: float, risk_tier: str", "Master student profile and current standing"),
        ("academic_records", "student_id, semester", "course_code: str, quiz_score: float, midterm_score: float, final_score: float, letter_grade: str", "Per-course grades and assessment marks"),
        ("attendance", "student_id, course_code", "total_classes: int, attended_classes: int, percentage: float, is_critical: bool", "Subject-level attendance tracking"),
        ("predictions", "student_id (unique)", "dropout_probability: float, predicted_next_cgpa: float, risk_level: str, trajectory: str", "Cached risk scores from predictive engine"),
        ("feedback", "ticket_id, status", "ticket_id: str, student_id: str, category: str, subject: str, message: str, status: str", "Student support and advising tickets"),
        ("course_demand", "semester, department", "course_code: str, historical_enrollment: int, predicted_demand: int, capacity: int", "Forecasted seat demand per course")
    ]
    for r_idx, (c_name, c_idx, c_fields, c_purp) in enumerate(schema_data, start=1):
        bg = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        for col_idx, val in enumerate([c_name, c_idx, c_fields, c_purp]):
            cell = schema_tbl.cell(r_idx, col_idx)
            cell.width = s_widths[col_idx]
            set_cell_background(cell, bg)
            set_cell_margins(cell, top=80, bottom=80, left=115, right=115)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            run = p.add_run(val)
            run.font.name = "Arial"
            run.font.size = Pt(8)
            if col_idx == 0:
                run.font.bold = True
                run.font.color.rgb = RGBColor(79, 70, 229)
            elif col_idx == 1:
                run.font.bold = True
                run.font.color.rgb = RGBColor(14, 165, 233)
            else:
                run.font.color.rgb = RGBColor(51, 65, 85)

    doc.add_paragraph().paragraph_format.space_after = Pt(6)

    add_screenshot_placeholder(
        doc,
        placeholder_title="MongoDB Atlas Cluster & Collection Explorer",
        suggested_dimensions="1440 x 850 px",
        guidelines="Atlas dashboard showing active collections, document count, and a sample student or prediction JSON document."
    )

    # --------------------------------------------------------------------------
    # 3. DATA PROCESSING WORKFLOWS & ETL PIPELINE
    # --------------------------------------------------------------------------
    add_section_heading(doc, "3.", "Data Processing Workflows & ETL Pipeline")

    p3 = doc.add_paragraph(
        "When an administrator uploads a student dataset through the ingestion page, api_upload_csv in "
        "analytics/admin_views.py runs a four-stage ETL workflow. It is built to handle large batches cleanly "
        "without timing out the web worker:"
    )
    p3.runs[0].font.name = "Arial"
    p3.runs[0].font.size = Pt(9.5)
    p3.runs[0].font.color.rgb = RGBColor(51, 65, 85)

    etl_steps = [
        ("1. File Parsing & Header Check: ", "Uploaded CSV or Excel files are decoded as UTF-8 and read via Pandas. Required columns (student_id, cgpa, attendance_rate) are verified before any database writes happen."),
        ("2. Cleaning & Range Clamping: ", "Missing numeric values are filled with department medians. Out-of-bounds numbers (like CGPA < 0.0 or > 4.0, or attendance > 100%) are clamped so bad input never breaks downstream charts."),
        ("3. Bulk Upserts to Atlas: ", "Records are batched into PyMongo UpdateOne(..., upsert=True) operations with ordered=False. Existing students are updated in place while new ones are inserted."),
        ("4. Immediate Re-Scoring: ", "Right after the bulk write succeeds, EduPredictMLService scores every updated student and writes fresh risk_level and predicted_next_cgpa values to the predictions collection.")
    ]
    for s_title, s_desc in etl_steps:
        add_bullet_item(doc, s_title, s_desc)

    add_screenshot_placeholder(
        doc,
        placeholder_title="Batch Data Ingestion & ETL Status Screen",
        suggested_dimensions="1440 x 850 px",
        guidelines="Screenshot of /admin/ingestion/ showing file upload, row validation summary, and sync confirmation."
    )

    # --------------------------------------------------------------------------
    # 4. PREDICTIVE MODELS & ALGORITHMS
    # --------------------------------------------------------------------------
    add_section_heading(doc, "4.", "Predictive Models & Statistical Engine")

    p4 = doc.add_paragraph(
        "The ml_engine package runs four scikit-learn models trained on historical Apache Parquet student records. "
        "Models are saved as .joblib files in ml_engine/saved_models/ and loaded once into memory when Django starts, "
        "keeping single-student predictions under a few milliseconds:"
    )
    p4.runs[0].font.name = "Arial"
    p4.runs[0].font.size = Pt(9.5)
    p4.runs[0].font.color.rgb = RGBColor(51, 65, 85)

    ml_tbl = doc.add_table(rows=5, cols=4)
    ml_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    ml_tbl.autofit = False
    set_table_borders(ml_tbl)

    ml_widths = [Inches(1.75), Inches(1.55), Inches(1.8), Inches(1.7)]
    style_table_header(ml_tbl, ["Model Purpose", "Algorithm", "Configuration", "Validation Score"], ml_widths)

    ml_data = [
        ("Dropout Risk Classifier", "HistGradientBoostingClassifier", "max_iter=200, learning_rate=0.08, min_samples_leaf=20, early_stopping=True", "93.05% ROC-AUC\n91.2% Recall"),
        ("Next-Term GPA Predictor", "HistGradientBoostingRegressor", "max_iter=150, loss='squared_error', l2_regularization=0.1", "RMSE: 0.18 GPA\nR-squared: 0.88"),
        ("Engagement Anomaly Detector", "IsolationForest", "n_estimators=100, contamination=0.05, random_state=42", "F1 Score: 0.89 on irregular activity"),
        ("Course Demand Forecaster", "Ridge / Polynomial Regressor", "alpha=1.0, degree=2 polynomial features", "MAE: 4.2 seats per course section")
    ]
    for r_idx, (m_task, m_algo, m_param, m_perf) in enumerate(ml_data, start=1):
        bg = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        for col_idx, val in enumerate([m_task, m_algo, m_param, m_perf]):
            cell = ml_tbl.cell(r_idx, col_idx)
            cell.width = ml_widths[col_idx]
            set_cell_background(cell, bg)
            set_cell_margins(cell, top=85, bottom=85, left=115, right=115)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            run = p.add_run(val)
            run.font.name = "Arial"
            run.font.size = Pt(8)
            if col_idx == 0:
                run.font.bold = True
                run.font.color.rgb = RGBColor(79, 70, 229)
            elif col_idx == 3:
                run.font.bold = True
                run.font.color.rgb = RGBColor(16, 185, 129)
            else:
                run.font.color.rgb = RGBColor(51, 65, 85)

    doc.add_paragraph().paragraph_format.space_after = Pt(6)

    add_code_block(
        doc,
"""# ml_engine/predictor.py - Core prediction method called by views and ETL
class EduPredictMLService:
    def predict_student(self, student_dict):
        df_input = pd.DataFrame([{
            'cgpa': float(student_dict.get('cgpa', 3.0)),
            'attendance_rate': float(student_dict.get('attendance_rate', 80.0)),
            'lms_engagement_score': float(student_dict.get('lms_engagement_score', 70)),
            'credits_completed': int(student_dict.get('credits_completed', 30)),
            'failed_courses': int(student_dict.get('failed_courses', 0))
        }])

        dropout_prob = float(self.dropout_model.predict_proba(df_input)[0][1])
        predicted_gpa = float(self.performance_model.predict(df_input)[0])
        risk_level = 'Critical' if dropout_prob > 0.65 else ('High' if dropout_prob > 0.40 else 'Low')

        return {
            'dropout_probability': round(dropout_prob * 100, 1),
            'predicted_next_cgpa': round(predicted_gpa, 2),
            'risk_level': risk_level,
            'trajectory': 'Declining' if predicted_gpa < student_dict.get('cgpa', 3.0) else 'Stable'
        }""",
        caption="RUNTIME PREDICTION SERVICE (ml_engine/predictor.py)"
    )

    add_screenshot_placeholder(
        doc,
        placeholder_title="Model Evaluation Metrics & Feature Importance",
        suggested_dimensions="1440 x 850 px",
        guidelines="Analyst model metrics view or training output showing ROC-AUC (93.05%), RMSE, and top predictive features."
    )

    # --------------------------------------------------------------------------
    # 5. SECURITY MIDDLEWARE & API CONTRACTS
    # --------------------------------------------------------------------------
    add_section_heading(doc, "5.", "Role-Based Security & API Endpoints")

    p5 = doc.add_paragraph(
        "Every HTTP request passes through RoleSecurityMiddleware in edupredict/middleware.py before reaching a view. "
        "If a user's session role does not match the route prefix (/admin/, /teacher/, /student/, /analyst/), "
        "the middleware redirects them back to their own portal instead of leaking data."
    )
    p5.runs[0].font.name = "Arial"
    p5.runs[0].font.size = Pt(9.5)
    p5.runs[0].font.color.rgb = RGBColor(51, 65, 85)

    api_tbl = doc.add_table(rows=6, cols=4)
    api_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    api_tbl.autofit = False
    set_table_borders(api_tbl)

    api_widths = [Inches(1.85), Inches(0.8), Inches(1.45), Inches(2.7)]
    style_table_header(api_tbl, ["Endpoint", "Method", "Allowed Roles", "Request & Response Shape"], api_widths)

    api_data = [
        ("/teacher/tickets/resolve/", "POST", "Teacher, Admin", "In: ticket_id | Out: {success: true, message: 'Ticket resolved'}"),
        ("/student/support/submit/", "POST", "Student, Admin", "In: category, subject, message | Out: {success: true, ticket_id: 'TCK-xxx'}"),
        ("/admin/ingestion/upload/", "POST", "Admin", "In: multipart CSV/XLSX | Out: {success: true, inserted_count: 500}"),
        ("/api/dashboard-data/", "GET", "Admin, Analyst", "Out: JSON summary with enrollment counts, risk breakdown, sync state"),
        ("/analyst/export/csv/", "GET", "Analyst, Admin", "Out: Downloadable text/csv stream of filtered student records")
    ]
    for r_idx, (a_url, a_m, a_r, a_p) in enumerate(api_data, start=1):
        bg = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        for col_idx, val in enumerate([a_url, a_m, a_r, a_p]):
            cell = api_tbl.cell(r_idx, col_idx)
            cell.width = api_widths[col_idx]
            set_cell_background(cell, bg)
            set_cell_margins(cell, top=80, bottom=80, left=115, right=115)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            run = p.add_run(val)
            run.font.name = "Arial"
            run.font.size = Pt(8)
            if col_idx == 0:
                run.font.bold = True
                run.font.color.rgb = RGBColor(79, 70, 229)
            elif col_idx == 1:
                run.font.bold = True
                run.font.color.rgb = RGBColor(16, 185, 129)
            else:
                run.font.color.rgb = RGBColor(51, 65, 85)

    doc.add_paragraph().paragraph_format.space_after = Pt(6)

    add_screenshot_placeholder(
        doc,
        placeholder_title="Network Inspector & Role Access Enforcement",
        suggested_dimensions="1440 x 850 px",
        guidelines="Browser DevTools Network tab or terminal log showing API JSON payload and RBAC redirect behavior."
    )

    # --------------------------------------------------------------------------
    # 6. DEVELOPER MAINTENANCE & EXTENSION GUIDE
    # --------------------------------------------------------------------------
    add_section_heading(doc, "6.", "Maintenance & Extending the Codebase")

    p6 = doc.add_paragraph(
        "Follow these conventions when adding new features, fixing bugs, or setting up the project on a new machine:"
    )
    p6.runs[0].font.name = "Arial"
    p6.runs[0].font.size = Pt(9.5)
    p6.runs[0].font.color.rgb = RGBColor(51, 65, 85)

    dev_guidelines = [
        ("Dependency Compatibility: ", "Always install packages from requirements.txt using flexible ranges (pip install -r requirements.txt). Avoid pinning exact patch versions so Python 3.10 through 3.14 environments install cleanly."),
        ("Adding New Collections: ", "Define the collection name constant in edupredict/db.py first, then import it in your view file. Never scatter raw collection strings across views."),
        ("Protecting New Routes: ", "Add @role_required(['role']) on the view function AND register the URL prefix in edupredict/middleware.py so both layers agree."),
        ("Retraining Predictive Models: ", "Put updated Parquet files under data/parquet/, run python ml_engine/train_models.py, and restart the Django server so EduPredictMLService reloads the new .joblib files."),
        ("Keeping the UI Consistent: ", "Use the shared Slate 900, Slate 800, and Indigo 600 classes in static/css/global.css instead of writing one-off inline <style> blocks.")
    ]
    for g_title, g_desc in dev_guidelines:
        add_bullet_item(doc, g_title, g_desc)

    add_code_block(
        doc,
"""# Local setup & verification commands
$ python -m venv venv
$ source venv/bin/activate        # On Windows: venv\\Scripts\\activate
$ pip install -r requirements.txt

# Run Django system checks and end-to-end portal tests
$ python manage.py check
$ python tests_e2e_portals.py

# Expected output:
# [OK] Auth Gateway & CSRF Validation: PASSED
# [OK] Admin Portal & Ingestion: PASSED
# [OK] Teacher Gradebook & Ticket Desk: PASSED
# [OK] Student Dashboard & Simulator: PASSED
# [OK] Analyst Trends & CSV Export: PASSED""",
        caption="ENVIRONMENT SETUP & VERIFICATION COMMANDS"
    )

    add_screenshot_placeholder(
        doc,
        placeholder_title="Test Suite Execution & System Check Output",
        suggested_dimensions="1440 x 800 px",
        guidelines="Terminal screenshot showing manage.py check and tests_e2e_portals.py passing with zero errors."
    )

    out_file = "EduPredict_Developer_Documentation.docx"
    doc.save(out_file)
    print(f"Developer Documentation successfully created: {out_file} ({os.path.getsize(out_file)} bytes)")


if __name__ == '__main__':
    build_developer_documentation()
