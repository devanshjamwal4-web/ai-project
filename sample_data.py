"""
Sample data generator for AI-Based Examination Seating Arrangement System.
Creates mock Excel and PDF roster files for immediate testing, including:
1. Multi-department student lists (CS, EE, ME, CE)
2. Sample PDF rosters
3. Sample Absentee/Deletion PDF to test student removal by PDF upload.
"""

import os
import io
import math
import pandas as pd
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors


MOCK_STUDENTS = [
    # Computer Science & Engg (CS)
    {"roll_no": "CS2026-01", "name": "Aarav Sharma", "department": "CSE", "subject": "Artificial Intelligence", "semester": "Sem-6"},
    {"roll_no": "CS2026-02", "name": "Bhavna Patel", "department": "CSE", "subject": "Artificial Intelligence", "semester": "Sem-6"},
    {"roll_no": "CS2026-03", "name": "Chetan Verma", "department": "CSE", "subject": "Artificial Intelligence", "semester": "Sem-6"},
    {"roll_no": "CS2026-04", "name": "Divya Reddy", "department": "CSE", "subject": "Artificial Intelligence", "semester": "Sem-6"},
    {"roll_no": "CS2026-05", "name": "Eshan Gupta", "department": "CSE", "subject": "Artificial Intelligence", "semester": "Sem-6"},
    {"roll_no": "CS2026-06", "name": "Farhan Khan", "department": "CSE", "subject": "Artificial Intelligence", "semester": "Sem-6"},
    {"roll_no": "CS2026-07", "name": "Geeta Joshi", "department": "CSE", "subject": "Artificial Intelligence", "semester": "Sem-6"},
    {"roll_no": "CS2026-08", "name": "Harsh Malhotra", "department": "CSE", "subject": "Artificial Intelligence", "semester": "Sem-6"},

    # Electrical & Electronics Engg (EEE)
    {"roll_no": "EE2026-01", "name": "Ishaan Nair", "department": "EEE", "subject": "Power Systems", "semester": "Sem-6"},
    {"roll_no": "EE2026-02", "name": "Juhi Deshmukh", "department": "EEE", "subject": "Power Systems", "semester": "Sem-6"},
    {"roll_no": "EE2026-03", "name": "Kunal Singhania", "department": "EEE", "subject": "Power Systems", "semester": "Sem-6"},
    {"roll_no": "EE2026-04", "name": "Lavanya Iyer", "department": "EEE", "subject": "Power Systems", "semester": "Sem-6"},
    {"roll_no": "EE2026-05", "name": "Manish Rao", "department": "EEE", "subject": "Power Systems", "semester": "Sem-6"},
    {"roll_no": "EE2026-06", "name": "Neha Kapoor", "department": "EEE", "subject": "Power Systems", "semester": "Sem-6"},
    {"roll_no": "EE2026-07", "name": "Omkar Mishra", "department": "EEE", "subject": "Power Systems", "semester": "Sem-6"},
    {"roll_no": "EE2026-08", "name": "Pooja Hegde", "department": "EEE", "subject": "Power Systems", "semester": "Sem-6"},

    # Mechanical Engg (ME)
    {"roll_no": "ME2026-01", "name": "Rahul Chauhan", "department": "MECH", "subject": "Thermodynamics II", "semester": "Sem-6"},
    {"roll_no": "ME2026-02", "name": "Siddharth Bose", "department": "MECH", "subject": "Thermodynamics II", "semester": "Sem-6"},
    {"roll_no": "ME2026-03", "name": "Tanya Roy", "department": "MECH", "subject": "Thermodynamics II", "semester": "Sem-6"},
    {"roll_no": "ME2026-04", "name": "Utkarsh Saxena", "department": "MECH", "subject": "Thermodynamics II", "semester": "Sem-6"},
    {"roll_no": "ME2026-05", "name": "Varun Bhatia", "department": "MECH", "subject": "Thermodynamics II", "semester": "Sem-6"},
    {"roll_no": "ME2026-06", "name": "Waseem Akhtar", "department": "MECH", "subject": "Thermodynamics II", "semester": "Sem-6"},
    {"roll_no": "ME2026-07", "name": "Yash Mehra", "department": "MECH", "subject": "Thermodynamics II", "semester": "Sem-6"},
    {"roll_no": "ME2026-08", "name": "Zoya Siddiqui", "department": "MECH", "subject": "Thermodynamics II", "semester": "Sem-6"},

    # Civil Engg (CE)
    {"roll_no": "CE2026-01", "name": "Aditya Kulkarni", "department": "CIVIL", "subject": "Structural Analysis", "semester": "Sem-6"},
    {"roll_no": "CE2026-02", "name": "Binit Mukherjee", "department": "CIVIL", "subject": "Structural Analysis", "semester": "Sem-6"},
    {"roll_no": "CE2026-03", "name": "Chirag Sethi", "department": "CIVIL", "subject": "Structural Analysis", "semester": "Sem-6"},
    {"roll_no": "CE2026-04", "name": "Deepika Sen", "department": "CIVIL", "subject": "Structural Analysis", "semester": "Sem-6"},
    {"roll_no": "CE2026-05", "name": "Gaurav Agarwal", "department": "CIVIL", "subject": "Structural Analysis", "semester": "Sem-6"},
    {"roll_no": "CE2026-06", "name": "Heena Fathima", "department": "CIVIL", "subject": "Structural Analysis", "semester": "Sem-6"},
    {"roll_no": "CE2026-07", "name": "Karthik Subramanian", "department": "CIVIL", "subject": "Structural Analysis", "semester": "Sem-6"},
    {"roll_no": "CE2026-08", "name": "Preeti Nambiar", "department": "CIVIL", "subject": "Structural Analysis", "semester": "Sem-6"},
]


def create_pdf_from_records(records: list, title: str, subtitle: str = "") -> bytes:
    """Generate a clean tabular PDF using ReportLab and return bytes."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, leftMargin=36, rightMargin=36, topMargin=36, bottomMargin=36)
    elements = []

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontSize=18,
        leading=22,
        textColor=colors.HexColor("#0f172a"),
        alignment=1, # Center
        fontName='Helvetica-Bold'
    )
    sub_style = ParagraphStyle(
        'DocSub',
        parent=styles['Normal'],
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#64748b"),
        alignment=1
    )

    elements.append(Paragraph(title, title_style))
    if subtitle:
        elements.append(Paragraph(subtitle, sub_style))
    elements.append(Spacer(1, 15))

    # Build Table
    table_data = [["Roll No", "Student Name", "Department", "Subject", "Semester"]]
    for r in records:
        table_data.append([
            r.get("roll_no", ""),
            r.get("name", ""),
            r.get("department", ""),
            r.get("subject", ""),
            r.get("semester", "")
        ])

    table = Table(table_data, colWidths=[90, 160, 90, 140, 60])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1e1b4b")),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
        ('TOPPADDING', (0, 0), (-1, 0), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.HexColor("#ffffff"), colors.HexColor("#f8fafc")]),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))

    elements.append(table)
    doc.build(elements)
    buffer.seek(0)
    return buffer.getvalue()


__all__ = [
    "get_default_students_dataframe",
    "get_dav_college_roster_df",
    "get_dav_college_rooms",
    "get_sample_30_students_df",
    "get_sample_300_students_df",
    "generate_sample_files",
    "create_pdf_from_records",
    "MOCK_STUDENTS"
]


def get_default_students_dataframe() -> pd.DataFrame:
    """Return default starter DataFrame with 32 students across 4 departments."""
    return pd.DataFrame(MOCK_STUDENTS)


def get_sample_30_students_df() -> pd.DataFrame:
    """Return a representative sample of 30 students with mixed departments for quick testing."""
    full_df = get_dav_college_roster_df()
    if len(full_df) >= 30:
        # Sample evenly across departments
        sampled = full_df.groupby("department", group_keys=False).apply(
            lambda x: x.head(math.ceil(30 / max(1, full_df["department"].nunique())))
        ).head(30).reset_index(drop=True)
        return sampled
    return full_df.head(30)


def get_sample_300_students_df() -> pd.DataFrame:
    """Return a representative sample of 300 students with mixed departments for quick testing."""
    full_df = get_dav_college_roster_df()
    if len(full_df) >= 300:
        return full_df.head(300).reset_index(drop=True)
    return full_df


def get_dav_college_roster_df() -> pd.DataFrame:
    """Load the full DAV University real examination roster (554 candidates)."""
    csv_path = os.path.join(os.path.dirname(__file__), "sample_files", "dav_college_roster.csv")
    if os.path.exists(csv_path):
        from parser import parse_excel_or_csv
        with open(csv_path, "rb") as f:
            return parse_excel_or_csv(f.read(), "dav_college_roster.csv")
    return get_default_students_dataframe()


def get_dav_college_rooms():
    """Return the 12 actual examination halls configured for the examination session."""
    from ai_engine import RoomLayout
    hall_names = [
        "AC-216", "AC-317", "AC-210", "AC-215", "AC-311", "AC-110",
        "AC-114", "AC-211", "AC-312", "AC-111", "AC-301", "AC-315"
    ]
    rooms = []
    for name in hall_names:
        rooms.append(RoomLayout(f"hall_{name.lower().replace('-', '_')}", name, rows=11, cols=6, bench_capacity=1))
    return rooms


def generate_sample_files(target_dir: str):
    """Generate sample files into a folder for quick upload testing."""
    os.makedirs(target_dir, exist_ok=True)
    df = pd.DataFrame(MOCK_STUDENTS)

    # 1. CSE Excel
    cs_df = df[df["department"] == "CSE"]
    cs_path = os.path.join(target_dir, "sample_cse_students.xlsx")
    cs_df.to_excel(cs_path, index=False)

    # 2. EEE Excel
    ee_df = df[df["department"] == "EEE"]
    ee_path = os.path.join(target_dir, "sample_eee_students.xlsx")
    ee_df.to_excel(ee_path, index=False)

    # 3. MECH PDF
    me_records = df[df["department"] == "MECH"].to_dict("records")
    me_pdf_bytes = create_pdf_from_records(
        me_records,
        "Mechanical Engineering Exam Candidate List",
        "Spring 2026 Final Examination"
    )
    with open(os.path.join(target_dir, "sample_mech_students.pdf"), "wb") as f:
        f.write(me_pdf_bytes)

    # 4. 30 Students Sample (Mixed Departments)
    sample_30 = get_sample_30_students_df()
    sample_30.to_excel(os.path.join(target_dir, "sample_30_students.xlsx"), index=False)

    # 5. 300 Students Sample (Mixed Departments)
    sample_300 = get_sample_300_students_df()
    sample_300.to_excel(os.path.join(target_dir, "sample_300_students.xlsx"), index=False)

    # 6. Absentee / Deletion PDF
    absent_records = [
        {"roll_no": "CS2026-04", "name": "Divya Reddy", "department": "CSE", "subject": "Debarred / Absent", "semester": "Sem-6"},
        {"roll_no": "EE2026-07", "name": "Omkar Mishra", "department": "EEE", "subject": "Withdrawn", "semester": "Sem-6"}
    ]
    absent_pdf_bytes = create_pdf_from_records(
        absent_records,
        "Disqualified / Absentee Examination List",
        "Official De-registration Notification - Spring 2026"
    )
    with open(os.path.join(target_dir, "sample_absentee_deletion.pdf"), "wb") as f:
        f.write(absent_pdf_bytes)
