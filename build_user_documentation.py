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


def add_sub_heading(doc, title_str, color=(79, 70, 229)):
    """Adds a compact subsection title for tutorials and walkthroughs."""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(3)
    r = p.add_run(title_str)
    r.font.name = "Arial"
    r.font.size = Pt(10.5)
    r.font.bold = True
    r.font.color.rgb = RGBColor(*color)


def add_body_paragraph(doc, text):
    """Adds a standard readable paragraph in Slate 700."""
    p = doc.add_paragraph(text)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(6)
    run = p.runs[0]
    run.font.name = "Arial"
    run.font.size = Pt(9.5)
    run.font.color.rgb = RGBColor(51, 65, 85)
    return p


def add_callout(doc, text, title="QUICK TIP", border_color="4F46E5", bg_color="F8FAFC", title_color=(79, 70, 229)):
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


def add_tutorial_box(doc, title, steps):
    """Adds a dark Slate 900 step-by-step tutorial box with Sky Blue left border."""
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
    p.paragraph_format.space_after = Pt(3)

    run_cap = p.add_run(f"{title}\n")
    run_cap.font.name = "Arial"
    run_cap.font.size = Pt(9)
    run_cap.font.bold = True
    run_cap.font.color.rgb = RGBColor(56, 189, 248)  # Sky 400

    for idx, step in enumerate(steps, start=1):
        suffix = "\n" if idx < len(steps) else ""
        r_step = p.add_run(f"Step {idx}: {step}{suffix}")
        r_step.font.name = "Arial"
        r_step.font.size = Pt(8.5)
        r_step.font.color.rgb = RGBColor(226, 232, 240)  # Slate 200

    p_after = doc.add_paragraph()
    p_after.paragraph_format.space_before = Pt(0)
    p_after.paragraph_format.space_after = Pt(5)


def add_screenshot_placeholder(doc, placeholder_title, suggested_dimensions="1440 x 900 px", guidelines=""):
    """Creates a clean framed placeholder box where screenshots can be pasted."""
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False

    cell = tbl.cell(0, 0)
    cell.width = Inches(6.8)
    set_cell_background(cell, "F8FAFC")  # Slate 50
    set_cell_margins(cell, top=210, bottom=210, left=190, right=190)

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


def build_user_documentation():
    doc = Document()

    for section in doc.sections:
        section.top_margin = Inches(0.75)
        section.bottom_margin = Inches(0.75)
        section.left_margin = Inches(0.75)
        section.right_margin = Inches(0.75)

        header = section.header
        hp = header.paragraphs[0]
        hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        hrun = hp.add_run("EduPredict  |  User Guide, Tutorials & FAQs")
        hrun.font.name = "Arial"
        hrun.font.size = Pt(8)
        hrun.font.color.rgb = RGBColor(148, 163, 184)

        footer = section.footer
        fp = footer.paragraphs[0]
        fp.alignment = WD_ALIGN_PARAGRAPH.LEFT
        frun = fp.add_run("EduPredict Academic Analytics Platform  -  User Documentation")
        frun.font.name = "Arial"
        frun.font.size = Pt(8)
        frun.font.color.rgb = RGBColor(148, 163, 184)

    # --------------------------------------------------------------------------
    # COVER HEADER
    # --------------------------------------------------------------------------
    p_pre = doc.add_paragraph()
    p_pre.paragraph_format.space_before = Pt(6)
    p_pre.paragraph_format.space_after = Pt(2)
    r_tag = p_pre.add_run("USER DOCUMENTATION  |  USER GUIDES, TUTORIALS & FAQS\n")
    r_tag.font.name = "Arial"
    r_tag.font.size = Pt(9.5)
    r_tag.font.bold = True
    r_tag.font.color.rgb = RGBColor(79, 70, 229)

    r_main = p_pre.add_run("EduPredict — User Guide & Portal Handbook")
    r_main.font.name = "Arial"
    r_main.font.size = Pt(21)
    r_main.font.bold = True
    r_main.font.color.rgb = RGBColor(15, 23, 42)

    p_sub = doc.add_paragraph()
    p_sub.paragraph_format.space_before = Pt(2)
    p_sub.paragraph_format.space_after = Pt(10)
    r_sub = p_sub.add_run(
        "A practical handbook for students, faculty members, academic analysts, and administrators. "
        "It walks you through signing in, reading your dashboards, completing everyday tasks with step-by-step tutorials, "
        "and finding quick answers in the FAQ section."
    )
    r_sub.font.name = "Arial"
    r_sub.font.size = Pt(10)
    r_sub.font.color.rgb = RGBColor(71, 85, 105)

    add_callout(
        doc,
        "EduPredict gives each role a dedicated workspace so you only see the tools relevant to your daily work. "
        "Students track grades, attendance, and support tickets; Faculty update marks and follow up on early warnings; "
        "Analysts study retention trends and course demand; Administrators manage accounts and bulk data uploads.",
        title="WHAT THIS HANDBOOK COVERS",
        border_color="4F46E5",
        bg_color="EEF2FF",
        title_color=(79, 70, 229)
    )

    # --------------------------------------------------------------------------
    # TEAM MEMBERS TABLE (4 MEMBERS - ID & NAME ONLY)
    # --------------------------------------------------------------------------
    add_sub_heading(doc, "Project Team Members")

    team_tbl = doc.add_table(rows=5, cols=3)
    team_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    team_tbl.autofit = False
    set_table_borders(team_tbl)

    t_widths = [Inches(1.0), Inches(2.4), Inches(3.4)]
    style_table_header(team_tbl, ["#", "Student ID", "Full Name"], t_widths)

    for r_idx in range(1, 5):
        bg = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        row_vals = [f"Member {r_idx}", f"[ Student ID {r_idx} ]", f"[ Team Member Name {r_idx} ]"]
        for c_idx, val in enumerate(row_vals):
            cell = team_tbl.cell(r_idx, c_idx)
            cell.width = t_widths[c_idx]
            set_cell_background(cell, bg)
            set_cell_margins(cell, top=90, bottom=90, left=120, right=120)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            run = p.add_run(val)
            run.font.name = "Arial"
            run.font.size = Pt(8.5)
            if c_idx == 0:
                run.font.bold = True
                run.font.color.rgb = RGBColor(79, 70, 229)
            else:
                run.font.bold = True
                run.font.color.rgb = RGBColor(100, 116, 139)

    doc.add_paragraph().paragraph_format.space_after = Pt(4)

    # --------------------------------------------------------------------------
    # 1. GETTING STARTED & SIGNING IN
    # --------------------------------------------------------------------------
    add_section_heading(doc, "1.", "Getting Started & Signing In")

    add_body_paragraph(
        doc,
        "When you open EduPredict in your browser, you land on a single sign-in screen (/login/). "
        "As soon as you enter your credentials, EduPredict checks your account role and takes you straight "
        "to your own portal dashboard."
    )

    portal_tbl = doc.add_table(rows=5, cols=4)
    portal_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    portal_tbl.autofit = False
    set_table_borders(portal_tbl)

    p_widths = [Inches(1.35), Inches(1.45), Inches(1.55), Inches(2.45)]
    style_table_header(portal_tbl, ["User Role", "Portal Name", "Home URL", "Main Everyday Tools"], p_widths)

    portal_rows = [
        ("Student", "Student Portal", "/student/dashboard/", "CGPA & risk summary, Academic Records, Attendance log, Advising & Support"),
        ("Teacher (Faculty)", "Faculty Portal", "/teacher/dashboard/", "Classroom Overview, Student Gradebook, At-Risk Predictions, Early Warnings, Advising Tickets"),
        ("Analyst", "Analyst Portal", "/analyst/dashboard/", "Macro Retention charts, Model Metrics, Course Demand forecasts, Reports & Exports"),
        ("Administrator", "Admin Command", "/dashboard/", "Executive Command, User Management, Data Ingestion, System Health, Cross-portal access")
    ]
    for r_idx, (u_role, u_portal, u_url, u_tools) in enumerate(portal_rows, start=1):
        bg = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate([u_role, u_portal, u_url, u_tools]):
            cell = portal_tbl.cell(r_idx, c_idx)
            cell.width = p_widths[c_idx]
            set_cell_background(cell, bg)
            set_cell_margins(cell, top=90, bottom=90, left=120, right=120)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            run = p.add_run(val)
            run.font.name = "Arial"
            run.font.size = Pt(8.5)
            if c_idx == 0:
                run.font.bold = True
                run.font.color.rgb = RGBColor(79, 70, 229)
            elif c_idx == 2:
                run.font.bold = True
                run.font.color.rgb = RGBColor(14, 165, 233)
            else:
                run.font.color.rgb = RGBColor(51, 65, 85)

    doc.add_paragraph().paragraph_format.space_after = Pt(6)

    add_tutorial_box(
        doc,
        "TUTORIAL 1: HOW TO SIGN IN AND NAVIGATE YOUR PORTAL",
        [
            "Open the application URL in Chrome, Edge, or Firefox to reach the Sign-In page (/login/).",
            "Enter your Username or Student ID (for example, STU-2023-0001) and password, or click one of the quick role buttons on the left panel if demo mode is enabled.",
            "Click Sign In. You will automatically land on your assigned portal home page.",
            "Use the dark Slate left sidebar to switch between pages. When you finish, click the Sign Out button at the bottom-left corner of the sidebar."
        ]
    )

    add_screenshot_placeholder(
        doc,
        placeholder_title="EduPredict Sign-In Screen & Role Selector",
        suggested_dimensions="1440 x 850 px",
        guidelines="Capture the /login/ page showing the username/password fields and the role selection panel."
    )

    # --------------------------------------------------------------------------
    # 2. STUDENT PORTAL USER GUIDE & TUTORIALS
    # --------------------------------------------------------------------------
    add_section_heading(doc, "2.", "Student Portal User Guide & Tutorials")

    add_body_paragraph(
        doc,
        "The Student Portal is built so you can check your academic standing at a glance without digging through spreadsheets. "
        "Your sidebar gives you four focused pages:"
    )

    student_pages = [
        ("Dashboard (/student/dashboard/): ", "Shows your live CGPA, overall attendance percentage, completed credits, current risk tier (Low, Moderate, or High), and next-semester forecast."),
        ("Academic Records (/student/records/): ", "Lists every enrolled course along with quiz, midterm, final exam scores, and letter grades across semesters."),
        ("Attendance (/student/attendance/): ", "Displays subject-by-subject class counts, attendance percentages, and highlights any subject nearing or below the 75% warning threshold."),
        ("Advising & Support (/student/support/): ", "Lets you message faculty advisors directly with academic, attendance, or technical questions and track responses in one place.")
    ]
    for s_lead, s_body in student_pages:
        add_bullet_item(doc, s_lead, s_body)

    add_tutorial_box(
        doc,
        "TUTORIAL 2: CHECKING YOUR ATTENDANCE & USING THE SIMULATOR",
        [
            "Click Attendance in the left sidebar (/student/attendance/) to view all your enrolled courses.",
            "Look at the status badges next to each course. Any course below 75% is highlighted so you know which classes need immediate priority.",
            "Use the interactive Attendance Simulator controls to test how attending or missing upcoming lectures changes your percentage before exams.",
            "Review your updated projection on the Dashboard to see how improving attendance stabilizes your overall standing."
        ]
    )

    add_screenshot_placeholder(
        doc,
        placeholder_title="Student Portal Dashboard & Academic Records",
        suggested_dimensions="1440 x 900 px",
        guidelines="Capture /student/dashboard/ showing KPI cards, CGPA trajectory chart, and navigation sidebar."
    )

    add_tutorial_box(
        doc,
        "TUTORIAL 3: SUBMITTING & TRACKING AN ADVISING TICKET",
        [
            "Open Advising & Support from the left sidebar (/student/support/).",
            "Choose a Ticket Category (Academic Advising, Attendance Issue, Grade Review, or Technical Help).",
            "Write a clear Subject line and describe your question in the Message box.",
            "Click Submit Ticket. Your ticket receives a unique ID (such as TCK-1042) and appears in your ticket history table with status Open until a faculty advisor resolves it."
        ]
    )

    add_screenshot_placeholder(
        doc,
        placeholder_title="Student Attendance Log & Advising Support Page",
        suggested_dimensions="1440 x 900 px",
        guidelines="Capture /student/attendance/ or /student/support/ showing subject attendance bars or the submitted tickets table."
    )

    # --------------------------------------------------------------------------
    # 3. FACULTY (TEACHER) PORTAL USER GUIDE & TUTORIALS
    # --------------------------------------------------------------------------
    add_section_heading(doc, "3.", "Faculty (Teacher) Portal User Guide")

    add_body_paragraph(
        doc,
        "The Faculty Portal helps instructors spot struggling students early, manage class marks, and answer student "
        "advising requests without switching between disconnected tools."
    )

    teacher_tbl = doc.add_table(rows=6, cols=3)
    teacher_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    teacher_tbl.autofit = False
    set_table_borders(teacher_tbl)

    tw = [Inches(1.75), Inches(1.7), Inches(3.35)]
    style_table_header(teacher_tbl, ["Sidebar Page", "Route", "How Faculty Use It"], tw)

    teacher_rows = [
        ("Classroom Overview", "/teacher/dashboard/", "View total assigned students, average class attendance, high-risk count, and grade trends."),
        ("Student Gradebook", "/teacher/students/", "Search students and update Quiz, Midterm, and Final exam marks directly inline."),
        ("At-Risk Predictions", "/teacher/predictions/", "Inspect predicted GPA and dropout risk percentages to prioritize outreach."),
        ("Early Warnings", "/teacher/alerts/", "Review automated attendance and grade drop alerts and mark interventions as completed."),
        ("Advising Tickets", "/teacher/tickets/", "Read incoming support tickets sent by students and mark them resolved after advising.")
    ]
    for r_idx, (tp_name, tp_url, tp_use) in enumerate(teacher_rows, start=1):
        bg = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate([tp_name, tp_url, tp_use]):
            cell = teacher_tbl.cell(r_idx, c_idx)
            cell.width = tw[c_idx]
            set_cell_background(cell, bg)
            set_cell_margins(cell, top=85, bottom=85, left=120, right=120)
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
                run.font.color.rgb = RGBColor(14, 165, 233)
            else:
                run.font.color.rgb = RGBColor(51, 65, 85)

    doc.add_paragraph().paragraph_format.space_after = Pt(6)

    add_tutorial_box(
        doc,
        "TUTORIAL 4: UPDATING GRADES & RESOLVING STUDENT TICKETS",
        [
            "To edit marks, open Student Gradebook (/teacher/students/), locate the student row, enter updated Quiz, Midterm, or Final scores, and click Save.",
            "Saved marks automatically recalculate the student's letter grade and refresh their predictive risk standing.",
            "To answer student requests, open Advising Tickets (/teacher/tickets/) in the sidebar.",
            "Review the student's category and message, follow up with the student, and click Resolve Ticket to update its status to Resolved."
        ]
    )

    add_screenshot_placeholder(
        doc,
        placeholder_title="Faculty Portal — Classroom Overview & Advising Tickets",
        suggested_dimensions="1440 x 900 px",
        guidelines="Capture /teacher/dashboard/ or /teacher/tickets/ showing risk summary cards or student ticket resolution controls."
    )

    # --------------------------------------------------------------------------
    # 4. ADMINISTRATOR & ANALYST PORTALS USER GUIDE
    # --------------------------------------------------------------------------
    add_section_heading(doc, "4.", "Administrator & Analyst Portals Guide")

    add_body_paragraph(
        doc,
        "Administrators keep institutional accounts and datasets running smoothly, while Analysts explore campus-wide "
        "performance patterns and export structured reports for academic leadership."
    )

    admin_analyst_tbl = doc.add_table(rows=5, cols=3)
    admin_analyst_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    admin_analyst_tbl.autofit = False
    set_table_borders(admin_analyst_tbl)

    aaw = [Inches(1.4), Inches(2.0), Inches(3.4)]
    style_table_header(admin_analyst_tbl, ["Role", "Page & Route", "Key Capabilities"], aaw)

    aa_rows = [
        ("Administrator", "Executive Command (/dashboard/)", "Institution-wide KPIs, live prediction sync status, and quick links to jump into any role portal."),
        ("Administrator", "User Management (/admin/users/)", "Create new Student, Faculty, Analyst, or Admin accounts and remove inactive users."),
        ("Administrator", "Data Ingestion (/admin/ingestion/)", "Download the sample CSV template and bulk-upload student datasets (.csv or .xlsx)."),
        ("Analyst", "Reports & Demand (/analyst/reports/, /analyst/demand/)", "Analyze department retention, forecast next-semester course seat demand, and export filtered CSV files.")
    ]
    for r_idx, (ar_role, ar_page, ar_cap) in enumerate(aa_rows, start=1):
        bg = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate([ar_role, ar_page, ar_cap]):
            cell = admin_analyst_tbl.cell(r_idx, c_idx)
            cell.width = aaw[c_idx]
            set_cell_background(cell, bg)
            set_cell_margins(cell, top=85, bottom=85, left=120, right=120)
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
                run.font.color.rgb = RGBColor(51, 65, 85)

    doc.add_paragraph().paragraph_format.space_after = Pt(6)

    add_tutorial_box(
        doc,
        "TUTORIAL 5: BULK UPLOADING STUDENT RECORDS (ADMINISTRATORS)",
        [
            "Go to Data Ingestion in the Admin sidebar (/admin/ingestion/).",
            "Click Download Sample CSV first if you need a clean template with the exact column headers (student_id, cgpa, attendance_rate, etc.).",
            "Select your prepared .csv or .xlsx file in the upload area and click Upload & Sync.",
            "Wait for the confirmation banner showing how many records were updated or added. Risk forecasts refresh automatically as part of the upload."
        ]
    )

    add_tutorial_box(
        doc,
        "TUTORIAL 6: EXPORTING FILTERED ANALYTICS REPORTS (ANALYSTS)",
        [
            "Sign in as an Analyst and open Reports & Exports (/analyst/reports/).",
            "Use the department, semester, or risk-level filters to narrow down the cohort you want to review.",
            "Click Export CSV (/analyst/export/csv/) to download a clean spreadsheet ready for Excel or academic committee briefings."
        ]
    )

    add_screenshot_placeholder(
        doc,
        placeholder_title="Administrator Command & Bulk Data Ingestion Screen",
        suggested_dimensions="1440 x 900 px",
        guidelines="Capture /dashboard/ or /admin/ingestion/ showing executive KPI cards and the CSV upload interface."
    )

    add_screenshot_placeholder(
        doc,
        placeholder_title="Analyst Portal — Macro Retention & Course Demand View",
        suggested_dimensions="1440 x 900 px",
        guidelines="Capture /analyst/dashboard/ or /analyst/demand/ showing department charts and capacity forecasts."
    )

    # --------------------------------------------------------------------------
    # 5. FREQUENTLY ASKED QUESTIONS (FAQS)
    # --------------------------------------------------------------------------
    add_section_heading(doc, "5.", "Frequently Asked Questions (FAQs)")

    add_body_paragraph(
        doc,
        "Quick answers to the most common questions from students, teachers, and staff:"
    )

    faq_tbl = doc.add_table(rows=9, cols=2)
    faq_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    faq_tbl.autofit = False
    set_table_borders(faq_tbl)

    fw = [Inches(2.5), Inches(4.3)]
    style_table_header(faq_tbl, ["Question", "Answer"], fw)

    faq_rows = [
        (
            "What username should students use to sign in?",
            "Students can sign in using their assigned Student ID (for example, STU-2023-0001) or the username created for them by an Administrator."
        ),
        (
            "Why did a link redirect me back to my own dashboard?",
            "Every portal is protected by role permissions. Students cannot open Admin or Faculty pages, and Faculty cannot open Admin settings. Administrators can switch between portals from the Admin sidebar."
        ),
        (
            "Who receives the support tickets I submit as a student?",
            "Tickets submitted on the Advising & Support page go directly to the Faculty Advising Tickets desk (/teacher/tickets/) so instructors and advisors can review and resolve them."
        ),
        (
            "How do I know if my attendance is in danger?",
            "Any course with attendance below 75% is flagged on your Attendance page and triggers an Early Warning notice for your instructor so you can catch up before finals."
        ),
        (
            "When do predicted GPA and risk levels update?",
            "Predictions update immediately whenever an instructor saves new grades in the Gradebook or an Administrator completes a bulk CSV/Excel upload."
        ),
        (
            "Which file formats work for bulk data uploads?",
            "The Data Ingestion tool accepts UTF-8 .csv files and .xlsx spreadsheets. Always match the column names provided in the Download Sample CSV template."
        ),
        (
            "Can Analysts or Admins download data for offline meetings?",
            "Yes. Open Reports & Exports in the Analyst Portal and click Export CSV to download a filtered spreadsheet of student performance and risk data."
        ),
        (
            "What should I do if a dashboard shows stale numbers or an error?",
            "First refresh your browser and verify you are still signed in. If data looks delayed, ask an Administrator to check Atlas & System Health (/admin/system/) to confirm database connectivity."
        )
    ]
    for r_idx, (q_text, a_text) in enumerate(faq_rows, start=1):
        bg = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate([q_text, a_text]):
            cell = faq_tbl.cell(r_idx, c_idx)
            cell.width = fw[c_idx]
            set_cell_background(cell, bg)
            set_cell_margins(cell, top=90, bottom=90, left=120, right=120)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            run = p.add_run(val)
            run.font.name = "Arial"
            run.font.size = Pt(8.5)
            if c_idx == 0:
                run.font.bold = True
                run.font.color.rgb = RGBColor(79, 70, 229)
            else:
                run.font.color.rgb = RGBColor(51, 65, 85)

    doc.add_paragraph().paragraph_format.space_after = Pt(6)

    add_callout(
        doc,
        "If you run into an account issue not covered in these FAQs—such as a forgotten password or an unlisted course—reach out "
        "to your campus Administrator via your institutional helpdesk or submit a ticket under Advising & Support.",
        title="NEED MORE HELP?",
        border_color="10B981",
        bg_color="ECFDF5",
        title_color=(16, 185, 129)
    )

    out_file = "EduPredict_User_Documentation.docx"
    doc.save(out_file)
    print(f"User Documentation successfully created: {out_file} ({os.path.getsize(out_file)} bytes)")


if __name__ == '__main__':
    build_user_documentation()
