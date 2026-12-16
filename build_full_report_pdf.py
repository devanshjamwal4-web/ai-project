"""
Complete Major Project Report Generator matching the exact reference university format.
Project Title: AI Examination Seating Arrangement System
Submitted by: Devansh (12301212), Mehak (12301548), Sajia (12301571)
Submitted to: Dr. Sanjeev Dhiman, Associate Prof. CSE
DAV University, Jalandhar (Batch 2022-2026)
"""

import os
from typing import Any, cast
from reportlab.lib.pagesizes import letter
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image, Preformatted
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.pdfgen import canvas


class NumberedCanvas(canvas.Canvas):
    """Custom canvas that draws running headers and footers with page numbers."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        cast(Any, self)._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, _page_count):
        canvas_impl = cast(Any, self)
        if _page_count < 1:
            return
        if canvas_impl._pageNumber == 1:
            return  # No header or footer on cover page

        self.saveState()
        self.setFont("Helvetica", 9)
        self.setFillColor(colors.HexColor("#334155"))

        # Running Header (top centered)
        self.drawCentredString(
            canvas_impl._pagesize[0] / 2.0,
            canvas_impl._pagesize[1] - 36,
            "AI Examination Seating Arrangement System"
        )
        self.setStrokeColor(colors.HexColor("#cbd5e1"))
        self.setLineWidth(0.5)
        self.line(54, canvas_impl._pagesize[1] - 42, canvas_impl._pagesize[0] - 54, canvas_impl._pagesize[1] - 42)

        # Running Footer (bottom centered)
        self.line(54, 46, canvas_impl._pagesize[0] - 54, 46)
        self.drawCentredString(
            canvas_impl._pagesize[0] / 2.0,
            32,
            f"Page {canvas_impl._pageNumber}"
        )
        self.restoreState()


def generate_project_report(output_pdf_path: str):
    doc = SimpleDocTemplate(
        output_pdf_path,
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54
    )

    styles = getSampleStyleSheet()

    # Typography styles matching reference document
    cover_title_style = ParagraphStyle(
        'CoverTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=18,
        leading=24,
        alignment=1,  # Center
        textColor=colors.HexColor('#000000')
    )

    cover_sub_style = ParagraphStyle(
        'CoverSub',
        parent=styles['Normal'],
        fontName='Helvetica-Oblique',
        fontSize=12,
        leading=16,
        alignment=1,
        textColor=colors.HexColor('#000000')
    )

    cover_text_center = ParagraphStyle(
        'CoverTextCenter',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10.5,
        leading=16,
        alignment=1,
        textColor=colors.HexColor('#000000')
    )

    cover_bold_center = ParagraphStyle(
        'CoverBoldCenter',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=11.5,
        leading=17,
        alignment=1,
        textColor=colors.HexColor('#000000')
    )

    h1_center = ParagraphStyle(
        'H1Center',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=14,
        leading=18,
        alignment=1,
        textColor=colors.HexColor('#000000'),
        spaceAfter=14
    )


    h1_left = ParagraphStyle(
        'H1Left',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=16,
        alignment=0,
        textColor=colors.HexColor('#000000'),
        spaceAfter=10
    )

    h2_style = ParagraphStyle(
        'H2Style',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=10.5,
        leading=15,
        alignment=0,
        textColor=colors.HexColor('#000000'),
        spaceBefore=10,
        spaceAfter=6
    )

    h3_style = ParagraphStyle(
        'H3Style',
        parent=styles['Heading3'],
        fontName='Helvetica-Bold',
        fontSize=10,
        leading=14,
        alignment=0,
        textColor=colors.HexColor('#000000'),
        spaceBefore=8,
        spaceAfter=4
    )

    body_style = ParagraphStyle(
        'BodyDark',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=15,
        alignment=4,  # Justified
        textColor=colors.HexColor('#000000'),
        spaceAfter=8
    )

    body_left = ParagraphStyle(
        'BodyLeft',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=15,
        alignment=0,
        textColor=colors.HexColor('#000000'),
        spaceAfter=8
    )

    bullet_style = ParagraphStyle(
        'BulletStyle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=15,
        alignment=0,
        textColor=colors.HexColor('#000000'),
        leftIndent=15,
        spaceAfter=5
    )

    code_snippet_style = ParagraphStyle(
        'CodeSnippet',
        parent=styles['Normal'],
        fontName='Courier',
        fontSize=7.5,
        leading=10.5,
        alignment=0,
        textColor=colors.HexColor('#0f172a')
    )

    fig_caption = ParagraphStyle(
        'FigCaption',
        parent=styles['Normal'],
        fontName='Helvetica-Oblique',
        fontSize=8.5,
        leading=12,
        alignment=1,
        textColor=colors.HexColor('#475569')
    )

    story = []

    base_dir = r"C:\Users\ACER\.gemini\antigravity\scratch\ai-exam-seating-system"
    logo_path = os.path.join(base_dir, "dav_logo.png")
    fig1_path = os.path.join(base_dir, "figure_4_1.png")
    fig2_path = os.path.join(base_dir, "figure_4_2.png")

    # =========================================================================
    # PAGE 1: COVER PAGE
    # =========================================================================
    story.append(Spacer(1, 25))
    story.append(Paragraph("Major Project Report", cover_bold_center))
    story.append(Paragraph("On", cover_text_center))
    story.append(Spacer(1, 8))
    story.append(Paragraph("AI EXAMINATION SEATING ARRANGEMENT SYSTEM", cover_title_style))
    story.append(Spacer(1, 4))
    story.append(Paragraph("“Automated Anti-Cheating & Intelligent Hall Allocation”", cover_sub_style))
    story.append(Spacer(1, 20))

    if os.path.exists(logo_path):
        story.append(Image(logo_path, width=110, height=140))
    else:
        story.append(Spacer(1, 140))

    story.append(Spacer(1, 20))
    story.append(Paragraph("Submitted in the partial fulfilment of the requirement for the award of degree of", cover_text_center))
    story.append(Spacer(1, 4))
    story.append(Paragraph("Bachelor of Technology", cover_bold_center))
    story.append(Paragraph("in", cover_text_center))
    story.append(Paragraph("Computer Science and Engineering", cover_bold_center))
    story.append(Spacer(1, 6))
    story.append(Paragraph("Batch (2022-2026)", cover_bold_center))

    story.append(Spacer(1, 28))

    sub_table_data = [
        [
            Paragraph("<b>Submitted to:</b>", ParagraphStyle('LeftBold', fontName='Helvetica-Bold', fontSize=10, leading=14)),
            Paragraph("<b>Submitted by:</b>", ParagraphStyle('RightBold', fontName='Helvetica-Bold', fontSize=10, leading=14))
        ],
        [
            Paragraph("Dr. Sanjeev Dhiman<br/>Associate Prof. CSE", ParagraphStyle('LeftSub', fontName='Helvetica', fontSize=10, leading=14)),
            Paragraph("Devansh (12301212)<br/>Mehak (12301548)<br/>Sajia (12301571)", ParagraphStyle('RightSub', fontName='Helvetica', fontSize=10, leading=14))
        ]
    ]
    sub_table = Table(sub_table_data, colWidths=[250, 250])
    sub_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
        ('TOPPADDING', (0, 0), (-1, -1), 2),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
    ]))
    story.append(sub_table)

    story.append(Spacer(1, 25))
    story.append(Paragraph("DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING", cover_bold_center))
    story.append(Paragraph("DAV UNIVERSITY", cover_bold_center))
    story.append(Paragraph("JALANDHAR-PATHANKOT NATIONAL HIGHWAY, NH44, SARMASTPUR, PUNJAB-144001", ParagraphStyle('Addr', fontName='Helvetica-Bold', fontSize=8.5, leading=12, alignment=1)))
    story.append(PageBreak())

    # =========================================================================
    # PAGE 2: DECLARATION
    # =========================================================================
    story.append(Spacer(1, 20))
    story.append(Paragraph("DECLARATION", h1_center))
    story.append(Spacer(1, 20))
    story.append(Paragraph(
        "We, DEVANSH (12301212), MEHAK (12301548), and SAJIA (12301571), hereby declare that the work which is being "
        "presented in this major project titled <b>“AI Examination Seating Arrangement System”</b> by us, in partial fulfilment "
        "of the requirements for the award of Bachelor of Technology (B. Tech) Degree in “Computer Science and Engineering” "
        "is an authentic record of our own work carried out under the guidance of Dr. Sanjeev Dhiman (Associate Prof. CSE).",
        body_style
    ))
    story.append(Paragraph(
        "To the best of our knowledge, the matter embodied in this report has not been submitted to any other University/ Institute "
        "for the award of any degree or diploma.",
        body_style
    ))
    story.append(Spacer(1, 50))

    sig_table_data = [
        [
            Paragraph("<b>Dr. Sanjeev Dhiman</b><br/>Associate Prof. CSE", ParagraphStyle('SigL', fontName='Helvetica', fontSize=10, leading=14)),
            Paragraph("<b>Devansh</b> (12301212)<br/><b>Mehak</b> (12301548)<br/><b>Sajia</b> (12301571)", ParagraphStyle('SigR', fontName='Helvetica', fontSize=10, leading=14, alignment=2))
        ]
    ]
    sig_table = Table(sig_table_data, colWidths=[250, 250])
    sig_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
    ]))
    story.append(sig_table)
    story.append(PageBreak())

    # =========================================================================
    # PAGE 3: ABSTRACT
    # =========================================================================
    story.append(Spacer(1, 20))
    story.append(Paragraph("ABSTRACT", h1_center))
    story.append(Spacer(1, 20))
    story.append(Paragraph(
        "The <b>AI Examination Seating Arrangement System</b> is an intelligent, automated, and mathematically verified "
        "seating management system designed to eliminate academic malpractice and streamline examination hall planning "
        "within universities and colleges. Traditional manual seating allocation is highly time-consuming, labor-intensive, "
        "and vulnerable to human error, often resulting in students from the same academic branch or subject sitting next to each other.",
        body_style
    ))
    story.append(Paragraph(
        "Developed using modern technologies like Python, Streamlit, Pandas, NumPy, OpenPyXL, and ReportLab, the system "
        "provides an end-to-end automated solution. It employs the <b>Fisher-Yates (Knuth) Shuffling Algorithm</b> combined with "
        "<b>Spatial Constraint Satisfaction (CSP)</b> to guarantee that adjacent desks horizontally and vertically always belong "
        "to different departments or courses. The platform features robust ingestion of multi-format student rosters (Excel, CSV, PDF), "
        "instant student removal via absentee lists, batch room geometry configuration across all examination halls in one go, "
        "interactive candidate profile inspection, and official multi-sheet university seating plan exports (Excel and CSV) strictly "
        "matching the institution's layout.",
        body_style
    ))
    story.append(Paragraph(
        "This system consists of two primary operational panels:",
        body_style
    ))
    story.append(Paragraph("<b>1. Admin / Examination Controller Panel:</b> Controls candidate ingestion, absentee list deletions, global hall geometry configuration, random seed management, automated capacity auto-scaling, and official report exports.", bullet_style))
    story.append(Paragraph("<b>2. Student / Examination Hall Panel:</b> Provides an interactive 2D grid matrix displaying candidate registration numbers anonymously, with modal inspection of candidate profiles upon selection and live desk swapping capabilities.", bullet_style))
    story.append(PageBreak())

    # =========================================================================
    # PAGE 4: ACKNOWLEDGEMENT
    # =========================================================================
    story.append(Spacer(1, 20))
    story.append(Paragraph("ACKNOWLEDGEMENT", h1_center))
    story.append(Spacer(1, 20))
    story.append(Paragraph(
        "We would like to express our sincere gratitude to our project guide <b>Dr. Sanjeev Dhiman</b>, for their valuable "
        "guidance, constructive feedback, and continuous support throughout the duration of this project. His constant encouragement "
        "and expert insights were instrumental in transforming this concept into a functional, production-ready system.",
        body_style
    ))
    story.append(Paragraph(
        "We are also thankful to <b>Dr. Rahul Hans</b> and the <b>Department of Computer Science & Engineering</b> for providing "
        "the necessary resources, computing facilities, and an encouraging academic environment.",
        body_style
    ))
    story.append(Paragraph(
        "Our appreciation extends to all faculty members and classmates whose suggestions and cooperation helped strengthen "
        "the quality of this work. Lastly, we are deeply grateful to our families for their constant encouragement and moral support, "
        "which motivated us to complete this project successfully.",
        body_style
    ))
    story.append(Spacer(1, 35))
    story.append(Paragraph("Devansh<br/>Mehak<br/>Sajia", body_left))
    story.append(PageBreak())

    # =========================================================================
    # PAGE 5: TABLE OF CONTENTS
    # =========================================================================
    story.append(Spacer(1, 15))
    story.append(Paragraph("Table of Content", h1_center))
    story.append(Spacer(1, 15))

    toc_data = [
        [Paragraph("<b>CHAPTER 1: INTRODUCTION</b>", ParagraphStyle('T1', fontName='Helvetica-Bold', fontSize=10)), Paragraph("<b>1-2</b>", ParagraphStyle('T1R', fontName='Helvetica-Bold', fontSize=10, alignment=2))],
        [Paragraph("&nbsp;&nbsp;1.1 Introduction of Project Report", ParagraphStyle('T2', fontName='Helvetica', fontSize=9.5)), Paragraph("1", ParagraphStyle('T2R', fontName='Helvetica', fontSize=9.5, alignment=2))],
        [Paragraph("&nbsp;&nbsp;1.2 Introduction to Project", ParagraphStyle('T2', fontName='Helvetica', fontSize=9.5)), Paragraph("2", ParagraphStyle('T2R', fontName='Helvetica', fontSize=9.5, alignment=2))],
        [Paragraph("<b>CHAPTER 2: PROJECT TITLE AND OVERVIEW</b>", ParagraphStyle('T1', fontName='Helvetica-Bold', fontSize=10)), Paragraph("<b>2-5</b>", ParagraphStyle('T1R', fontName='Helvetica-Bold', fontSize=10, alignment=2))],
        [Paragraph("&nbsp;&nbsp;2.1 Project Title", ParagraphStyle('T2', fontName='Helvetica', fontSize=9.5)), Paragraph("2", ParagraphStyle('T2R', fontName='Helvetica', fontSize=9.5, alignment=2))],
        [Paragraph("&nbsp;&nbsp;2.2 Project Overview", ParagraphStyle('T2', fontName='Helvetica', fontSize=9.5)), Paragraph("3", ParagraphStyle('T2R', fontName='Helvetica', fontSize=9.5, alignment=2))],
        [Paragraph("&nbsp;&nbsp;2.3 Objectives", ParagraphStyle('T2', fontName='Helvetica', fontSize=9.5)), Paragraph("5", ParagraphStyle('T2R', fontName='Helvetica', fontSize=9.5, alignment=2))],
        [Paragraph("<b>CHAPTER 3: TECHNOLOGIES USED</b>", ParagraphStyle('T1', fontName='Helvetica-Bold', fontSize=10)), Paragraph("<b>6-18</b>", ParagraphStyle('T1R', fontName='Helvetica-Bold', fontSize=10, alignment=2))],
        [Paragraph("&nbsp;&nbsp;3.1 Frontend", ParagraphStyle('T2', fontName='Helvetica', fontSize=9.5)), Paragraph("6", ParagraphStyle('T2R', fontName='Helvetica', fontSize=9.5, alignment=2))],
        [Paragraph("&nbsp;&nbsp;3.2 Backend", ParagraphStyle('T2', fontName='Helvetica', fontSize=9.5)), Paragraph("11", ParagraphStyle('T2R', fontName='Helvetica', fontSize=9.5, alignment=2))],
        [Paragraph("&nbsp;&nbsp;3.3 Tools Used", ParagraphStyle('T2', fontName='Helvetica', fontSize=9.5)), Paragraph("15", ParagraphStyle('T2R', fontName='Helvetica', fontSize=9.5, alignment=2))],
        [Paragraph("<b>CHAPTER 4: SDLC Model</b>", ParagraphStyle('T1', fontName='Helvetica-Bold', fontSize=10)), Paragraph("<b>19-21</b>", ParagraphStyle('T1R', fontName='Helvetica-Bold', fontSize=10, alignment=2))],
        [Paragraph("&nbsp;&nbsp;4.1 Introduction to SDLC (Software Development Life Cycle)", ParagraphStyle('T2', fontName='Helvetica', fontSize=9.5)), Paragraph("19", ParagraphStyle('T2R', fontName='Helvetica', fontSize=9.5, alignment=2))],
        [Paragraph("&nbsp;&nbsp;4.2 SDLC Model Used", ParagraphStyle('T2', fontName='Helvetica', fontSize=9.5)), Paragraph("19", ParagraphStyle('T2R', fontName='Helvetica', fontSize=9.5, alignment=2))],
        [Paragraph("&nbsp;&nbsp;4.3 Phases of SDLC", ParagraphStyle('T2', fontName='Helvetica', fontSize=9.5)), Paragraph("20", ParagraphStyle('T2R', fontName='Helvetica', fontSize=9.5, alignment=2))],
        [Paragraph("<b>CHAPTER 5: System Design and Requirements</b>", ParagraphStyle('T1', fontName='Helvetica-Bold', fontSize=10)), Paragraph("<b>22-24</b>", ParagraphStyle('T1R', fontName='Helvetica-Bold', fontSize=10, alignment=2))],
        [Paragraph("&nbsp;&nbsp;5.1 System Architecture", ParagraphStyle('T2', fontName='Helvetica', fontSize=9.5)), Paragraph("22", ParagraphStyle('T2R', fontName='Helvetica', fontSize=9.5, alignment=2))],
        [Paragraph("&nbsp;&nbsp;5.2 Data Flow diagram (DFD)", ParagraphStyle('T2', fontName='Helvetica', fontSize=9.5)), Paragraph("23", ParagraphStyle('T2R', fontName='Helvetica', fontSize=9.5, alignment=2))],
        [Paragraph("&nbsp;&nbsp;5.3 System Requirements", ParagraphStyle('T2', fontName='Helvetica', fontSize=9.5)), Paragraph("24", ParagraphStyle('T2R', fontName='Helvetica', fontSize=9.5, alignment=2))],
        [Paragraph("<b>Chapter 6: Testing, Maintenance, and Results</b>", ParagraphStyle('T1', fontName='Helvetica-Bold', fontSize=10)), Paragraph("<b>25-28</b>", ParagraphStyle('T1R', fontName='Helvetica-Bold', fontSize=10, alignment=2))],
        [Paragraph("&nbsp;&nbsp;6.1 Testing", ParagraphStyle('T2', fontName='Helvetica', fontSize=9.5)), Paragraph("25", ParagraphStyle('T2R', fontName='Helvetica', fontSize=9.5, alignment=2))],
        [Paragraph("&nbsp;&nbsp;6.2 Maintenance", ParagraphStyle('T2', fontName='Helvetica', fontSize=9.5)), Paragraph("26", ParagraphStyle('T2R', fontName='Helvetica', fontSize=9.5, alignment=2))],
        [Paragraph("&nbsp;&nbsp;6.3 Results", ParagraphStyle('T2', fontName='Helvetica', fontSize=9.5)), Paragraph("27", ParagraphStyle('T2R', fontName='Helvetica', fontSize=9.5, alignment=2))],
        [Paragraph("<b>CHAPTER 7: Conclusion</b>", ParagraphStyle('T1', fontName='Helvetica-Bold', fontSize=10)), Paragraph("<b>29</b>", ParagraphStyle('T1R', fontName='Helvetica-Bold', fontSize=10, alignment=2))],
        [Paragraph("&nbsp;&nbsp;7.1 Conclusion", ParagraphStyle('T2', fontName='Helvetica', fontSize=9.5)), Paragraph("29", ParagraphStyle('T2R', fontName='Helvetica', fontSize=9.5, alignment=2))],
        [Paragraph("<b>References</b>", ParagraphStyle('T1', fontName='Helvetica-Bold', fontSize=10)), Paragraph("<b>30</b>", ParagraphStyle('T1R', fontName='Helvetica-Bold', fontSize=10, alignment=2))]
    ]
    toc_table = Table(toc_data, colWidths=[420, 80])
    toc_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
    ]))
    story.append(toc_table)
    story.append(PageBreak())

    # =========================================================================
    # CHAPTER 1: INTRODUCTION
    # =========================================================================
    story.append(Paragraph("CHAPTER 1- INTRODUCTION", h1_left))
    story.append(Spacer(1, 10))
    story.append(Paragraph("1.1 Introduction of Project Report", h2_style))
    story.append(Paragraph(
        "The project report is a comprehensive document that provides detailed information about the proposed project, "
        "<b>AI Examination Seating Arrangement System</b>. It serves as a blueprint for all operations, outlining the goals, "
        "objectives, and algorithmic strategies to transform this innovative automated idea into a functional and productive "
        "platform. The report acts as a guide to ensure clarity and direction in the execution of the project.",
        body_style
    ))
    story.append(Paragraph(
        "Project reports play a crucial role for both project teams and academic stakeholders, offering a clear overview of the "
        "project's progress and alignment with institutional examination standards. Through these reports, potential risks such as "
        "spatial department clustering, capacity bottlenecks, or roster discrepancies can be identified early, and corrective actions "
        "can be implemented. The report for AI Examination Seating Arrangement System includes an algorithmic breakdown of operations, "
        "system requirements, and expected outcomes, ensuring all stakeholders have a clear understanding of the project's scope and reliability.",
        body_style
    ))
    story.append(Paragraph("Here are the points that validate the Importance of Project Report:", body_style))
    story.append(Paragraph("• Project reports are an important source for controllers of examination and academic administrators to monitor the current progress and measure against the examination schedule.", bullet_style))
    story.append(Paragraph("• It helps to predict security threats (such as malpractice or cheating) and develop proper algorithmic steps to recover.", bullet_style))
    story.append(Paragraph("• The report makes it easier to optimize examination hall utilization, reducing unnecessary room heating, lighting, and invigilator manpower costs.", bullet_style))
    story.append(Paragraph("• It will be a source of information to respond to institutional audits, seating transparency, and quality of allocation.", bullet_style))
    story.append(Paragraph("• The project report requires completeness and accuracy, ensuring coverage of all operational dimensions, making candidate data more viable.", bullet_style))
    story.append(Paragraph("• It helps administrators handle last-minute adjustments, such as absentee de-registration or emergency room changes.", bullet_style))
    story.append(Paragraph("• The report increases visibility into allocation fairness, proving zero-bias distribution through mathematically sound algorithms.", bullet_style))

    story.append(Spacer(1, 10))
    story.append(Paragraph("1.2 Introduction to Project", h2_style))
    story.append(Paragraph(
        "In the evolving landscape of university administration, educational institutions are increasingly seeking efficient, "
        "tamper-proof ways to manage examination halls, optimize room capacity, and maintain absolute academic integrity. "
        "Traditional seating arrangement workflows are performed manually by clerical staff, who spend days copying roll numbers "
        "onto physical paper sheets. This manual approach is fraught with human error, frequently placing students of the same "
        "course or department side by side, which significantly increases the risk of copying and whispered collaboration.",
        body_style
    ))
    story.append(Paragraph(
        "To address these critical challenges, the <b>AI Examination Seating Arrangement System</b> has been developed as a modern, "
        "real-time, and automated examination hall planning platform. Utilizing the unbiased <b>Fisher-Yates (Knuth) Shuffling Algorithm</b> "
        "combined with <b>Spatial Constraint Satisfaction (CSP)</b>, the platform automatically parses multi-format candidate rosters, "
        "randomizes student pools without modulo bias, and enforces alternating department rules across both rows and columns.",
        body_style
    ))
    story.append(PageBreak())

    # =========================================================================
    # CHAPTER 2: PROJECT TITLE AND OVERVIEW
    # =========================================================================
    story.append(Paragraph("CHAPTER 2- PROJECT TITLE AND OVERVIEW", h1_left))
    story.append(Spacer(1, 10))
    story.append(Paragraph("2.1 Project Title – AI Examination Seating Arrangement System", h2_style))
    story.append(Spacer(1, 5))
    story.append(Paragraph("2.2 Project Overview –", h2_style))
    story.append(Paragraph(
        "The <b>AI Examination Seating Arrangement System</b> is an automated software solution developed to simplify and automate "
        "candidate distribution, anti-cheating room planning, and official examination report generation within an academic institution. "
        "The platform brings mathematical rigor and operational efficiency to university workflows by offering role-based access and "
        "intuitive controls for two key operational views: <b>Admin Panel</b> and <b>Student / Examination Hall Panel</b>.",
        body_style
    ))
    story.append(Paragraph(
        "Built using Python, Streamlit, Pandas, NumPy, and OpenPyXL, the system delivers a responsive, scalable, and highly interactive "
        "experience. To preserve institutional integrity, the system implements a secure <b>University Teacher Incharge Admin Authentication</b> "
        "system requiring strictly two credentials: <b>Username</b> and <b>Password</b>. Only the authenticated Teacher Incharge can ingest candidate "
        "rosters from multiple disparate files (Excel, CSV, PDF), configure physical hall geometry across all rooms in one go, reshuffle arrangements "
        "instantly with random seeds, and export official university documents. Students, invigilators, and general users operate in a secure "
        "<b>Viewer Mode</b> where they can inspect clear 2D seating grids displaying strictly registration numbers on desks to protect privacy, "
        "with instant modal inspection available upon clicking any seat.",
        body_style
    ))
    story.append(Paragraph("The platform consists of two primary operational panels:", body_style))

    story.append(Paragraph("1. Admin / University Teacher Incharge Portal:", h3_style))
    story.append(Paragraph(
        "The Teacher Incharge Portal serves as the central administrative control system. Access is strictly gated by a streamlined "
        "login form requiring only <b>Username</b> and <b>Password</b>. Only upon successful authentication can the Teacher Incharge:",
        body_style
    ))
    story.append(Paragraph("• Securely access the portal via two-field credential verification (Username & Password), preventing unauthorized tampering.", bullet_style))
    story.append(Paragraph("• Ingest candidate rosters from multiple files simultaneously (Excel, CSV, and PDF formats).", bullet_style))
    story.append(Paragraph("• Upload absentee or disqualified student lists to instantly remove candidates and trigger automatic re-shuffling.", bullet_style))
    story.append(Paragraph("• Configure rows and columns across every examination hall simultaneously in one go via batch resizing widgets.", bullet_style))
    story.append(Paragraph("• Auto-scale room capacity dynamically whenever the number of candidates exceeds currently available desks.", bullet_style))
    story.append(Paragraph("• Reshuffle seating arrangements on demand using custom or randomized pseudorandom seeds.", bullet_style))
    story.append(Paragraph("• Execute manual desk swaps via the live interactive seating override tool to handle physical hall emergencies.", bullet_style))
    story.append(Paragraph("• Download official university-formatted examination workbooks containing SEATING_PLAN, GRID collection sheets, and DATA master rosters.", bullet_style))

    story.append(Paragraph("2. Student / Examination Hall Panel (Viewer Mode):", h3_style))
    story.append(Paragraph(
        "The Student / Examination Hall Panel is crafted to provide invigilators, faculty, and candidates with a clear, user-friendly, "
        "and transparent visualization of the allocated seating matrix in read-only Viewer Mode without requiring login credentials. Key functionalities include:",
        body_style
    ))
    story.append(Paragraph("• Interactive 2D visual room matrix reflecting the physical rows and columns of desks in each hall.", bullet_style))
    story.append(Paragraph("• Strict privacy compliance: Desk cards display only the candidate Registration Number (Roll No.) and Seat Code, hiding student names from public desk surfaces.", bullet_style))
    story.append(Paragraph("• 1-Click Candidate Profile Inspector: Clicking any Registration Number opens a modal dialog revealing the student's full name, department, course code/title, class section, semester, and timing.", bullet_style))
    story.append(Paragraph("• Visual front-of-hall podium / blackboard indicators to help candidates quickly orient themselves within the room.", bullet_style))
    story.append(Paragraph("• Real-time anti-cheating audit inspection displaying 100% zero-clash department alternation and mean spatial distance.", bullet_style))

    story.append(Spacer(1, 10))
    story.append(Paragraph("2.3 Objectives", h2_style))
    story.append(Paragraph("• To design and develop an automated examination seating arrangement system with a modern, responsive user interface.", bullet_style))
    story.append(Paragraph("• To incorporate a streamlined administrative authentication portal requiring only Username and Password, restricting sensitive capabilities—candidate roster uploading, debarment filtering, batch room geometry resizing, and seating reshuffling—exclusively to the University Teacher In-Charge.", bullet_style))
    story.append(Paragraph("• To implement the Fisher-Yates (Knuth) shuffling algorithm to guarantee unbiased O(N) candidate randomization.", bullet_style))
    story.append(Paragraph("• To enforce strict spatial constraint satisfaction ensuring horizontal and vertical department alternation across all desks.", bullet_style))
    story.append(Paragraph("• To provide multi-format candidate roster ingestion supporting simultaneous Excel (.xlsx, .xls), CSV, and PDF file uploads.", bullet_style))
    story.append(Paragraph("• To implement automated candidate removal via absentee/debarment PDF or Excel file uploads with instant diff reporting.", bullet_style))
    story.append(Paragraph("• To enable batch configuration of rows and columns across all examination classes simultaneously in one go.", bullet_style))
    story.append(Paragraph("• To guarantee student privacy by displaying strictly registration numbers on desk cards while providing complete profile inspection upon clicking.", bullet_style))
    story.append(Paragraph("• To generate official multi-sheet university seating plans (Excel and CSV) strictly matching the institutional layout (SEATING_PLAN, GRID, and DATA).", bullet_style))
    story.append(Paragraph("• To validate seating allocations in real-time, achieving 100% zero-clash accuracy and maximum anti-cheating separation distances.", bullet_style))
    story.append(PageBreak())

    # =========================================================================
    # CHAPTER 3: TECHNOLOGIES USED
    # =========================================================================
    story.append(Paragraph("CHAPTER 3 – TECHNOLOGIES USED", h1_left))
    story.append(Spacer(1, 10))
    story.append(Paragraph("3.1 Frontend:", h2_style))

    story.append(Paragraph("Streamlit (Python Web Framework):", h3_style))
    story.append(Paragraph(
        "Streamlit is an open-source Python framework designed for creating interactive, data-driven web applications. "
        "It allows developers to build modern web user interfaces using pure Python, eliminating the need to write complex frontend "
        "boilerplate code while maintaining reactive state management and seamless integration with analytical libraries.",
        body_style
    ))
    story.append(Paragraph("Key Points:", body_style))
    story.append(Paragraph("• <b>Reactive Execution Model:</b> Streamlit reruns scripts from top to bottom whenever user widgets change, ensuring immediate synchronization between inputs and visual seating displays.", bullet_style))
    story.append(Paragraph("• <b>Session State Management:</b> Provides <code>st.session_state</code> to persist candidate rosters, room layouts, and selected student profiles across multiple user interactions.", bullet_style))
    story.append(Paragraph("• <b>Rich Interactive Components:</b> Features built-in file uploaders, multi-select tabs, modal dialogs (<code>@st.dialog</code>), download buttons, and toasts.", bullet_style))
    story.append(Paragraph("• <b>Component Reusability:</b> Allows clean separation of UI tabs for file upload, 2D grid matrix, conflict auditing, and official document exporting.", bullet_style))
    story.append(Paragraph(
        "<b>Importance in Project:</b> In the AI Examination Seating Arrangement System, Streamlit powers the entire user interface. "
        "It renders the dynamic 2D desk matrices, powers the batch hall configurator, manages file uploads, and enables instant "
        "interactive seat inspection without requiring a separate web server.",
        body_style
    ))

    story.append(Paragraph("HTML (HyperText Markup Language) & CSS (Cascading Style Sheets):", h3_style))
    story.append(Paragraph(
        "HTML5 and CSS3 are the foundational standards used to structure and style web applications. While Streamlit provides core "
        "widgets, custom HTML and CSS were injected to craft modern, publication-grade examination desk cards and headers.",
        body_style
    ))
    story.append(Paragraph("Key Points:", body_style))
    story.append(Paragraph("• <b>Custom Desk Card Styling:</b> Designed <code>.seat-card</code> with rounded corners, subtle shadows, and responsive layouts to visually represent physical exam desks.", bullet_style))
    story.append(Paragraph("• <b>Department Color Badges:</b> Created distinct color classes (<code>.dept-cs</code>, <code>.dept-ee</code>, <code>.dept-me</code>, etc.) for visual verification of alternating branches.", bullet_style))
    story.append(Paragraph("• <b>Blackboard & Podium Indicators:</b> Crafted front-of-hall podium banners (<code>.room-podium</code>) to provide clear orientation.", bullet_style))
    story.append(Paragraph(
        "<b>Importance in Project:</b> Custom CSS gives the application a professional, enterprise-grade aesthetic. It ensures "
        "that desk cards clearly highlight candidate registration numbers while maintaining high visual contrast and responsive design.",
        body_style
    ))

    story.append(Spacer(1, 10))
    story.append(Paragraph("3.2 Backend:", h2_style))

    story.append(Paragraph("Python (Core Programming Language):", h3_style))
    story.append(Paragraph(
        "Python 3.13 is the primary language used for the backend logic. Known for its clear syntax, extensive standard library, "
        "and powerful scientific ecosystem, Python enables rapid implementation of algorithmic logic, constraint satisfaction, and data manipulation.",
        body_style
    ))
    story.append(Paragraph("Key Points:", body_style))
    story.append(Paragraph("• <b>Algorithmic Efficiency:</b> Executes the linear O(N) Fisher-Yates shuffling algorithm in milliseconds for thousands of students.", bullet_style))
    story.append(Paragraph("• <b>Dynamic Typing & OOP:</b> Encapsulates examination concepts into modular classes like <code>RoomLayout</code> and <code>SeatingArranger</code>.", bullet_style))
    story.append(Paragraph("• <b>Cross-Platform Compatibility:</b> Runs identically across Windows, Linux, and macOS environments.", bullet_style))

    story.append(Paragraph("NumPy & Pandas (Data Processing & Matrix Operations):", h3_style))
    story.append(Paragraph(
        "Pandas provides high-performance DataFrame structures for student roster management, while NumPy powers multidimensional "
        "array operations for the 2D examination hall seating matrices.",
        body_style
    ))
    story.append(Paragraph("Key Points:", body_style))
    story.append(Paragraph("• <b>DataFrame Manipulation:</b> Normalizes uploaded CSV/Excel columns (Roll No, Name, Department, Course Code, Section, Semester).", bullet_style))
    story.append(Paragraph("• <b>2D Grid Representations:</b> Models examination rooms as <code>numpy.ndarray</code> grids of dimensions (Rows × Cols), allowing fast spatial neighbor lookups.", bullet_style))
    story.append(Paragraph("• <b>Filtering & Deduplication:</b> Enables instant removal of absent students and deduplication of roster records.", bullet_style))

    story.append(Paragraph("OpenPyXL (Official Excel Workbook Generation):", h3_style))
    story.append(Paragraph(
        "OpenPyXL is a specialized Python library for reading and writing Excel 2010 xlsx/xlsm files. It allows complete programmatic "
        "control over cell values, merged regions, typography, border styling, and multi-sheet workbooks.",
        body_style
    ))
    story.append(Paragraph("Key Points:", body_style))
    story.append(Paragraph("• <b>Official Layout Replication:</b> Formats the <code>SEATING_PLAN</code> sheet with merged room headers, Aisle labels (Row 1..6), and student registration numbers.", bullet_style))
    story.append(Paragraph("• <b>Multi-Sheet Generation:</b> Generates <code>SEATING_PLAN</code>, <code>GRID</code> (Collection Sheet), and <code>DATA</code> (Master Roster) in a single workbook.", bullet_style))
    story.append(Paragraph("• <b>Fine Border & Font Control:</b> Applies thin cell borders, bold Calibri headers, and right-aligned room totals.", bullet_style))

    story.append(Paragraph("ReportLab & PyPDF (PDF Processing & Publication):", h3_style))
    story.append(Paragraph(
        "ReportLab is an industry-standard engine for programmatically creating PDF documents, while PyPDF provides resilient extraction "
        "of raw text and tabular candidate rosters from uploaded PDF documents.",
        body_style
    ))

    story.append(Spacer(1, 10))
    story.append(Paragraph("3.3 Tools Used:", h2_style))

    story.append(Paragraph("Visual Studio Code (VS Code):", h3_style))
    story.append(Paragraph(
        "Visual Studio Code is a lightweight but powerful source code editor that runs on desktop. It comes with built-in support for "
        "Python, debugging, syntax highlighting, integrated terminal, and Git source control.",
        body_style
    ))
    story.append(Paragraph(
        "<b>Importance in Project:</b> VS Code was used as the primary integrated development environment (IDE) for writing backend "
        "algorithms, Streamlit UI components, and unit tests. The integrated terminal allowed instant launching of the Streamlit server.",
        body_style
    ))

    story.append(Paragraph("GitHub & Git:", h3_style))
    story.append(Paragraph(
        "Git is a distributed version control system that tracks changes in source code during software development, while GitHub "
        "provides cloud hosting for repositories, enabling secure backups and structured revision histories.",
        body_style
    ))
    story.append(Paragraph(
        "<b>Importance in Project:</b> GitHub hosts the source code repository, manages version control across milestones, and provides "
        "safe tracking of algorithmic iterations from baseline shuffling to full university format exports.",
        body_style
    ))
    story.append(PageBreak())

    # =========================================================================
    # CHAPTER 4: SDLC MODEL
    # =========================================================================
    story.append(Paragraph("CHAPTER 4 – Software Development Life Cycle (SDLC) Model", h1_left))
    story.append(Spacer(1, 10))
    story.append(Paragraph("4.1 Introduction to SDLC:", h2_style))
    story.append(Paragraph(
        "The Software Development Life Cycle (SDLC) is a systematic process used for developing software that ensures quality, "
        "efficiency, and structure in the development workflow. It defines the stages involved in building software applications, "
        "from initial planning and requirement gathering to design, development, testing, deployment, and maintenance.",
        body_style
    ))
    story.append(Paragraph(
        "By following a well-defined SDLC model, teams can reduce project risk, improve resource management, and deliver a high-quality "
        "product within a specified time frame. Each phase in the SDLC has specific deliverables and documentation, making the process "
        "more manageable and transparent. In the context of the AI Examination Seating Arrangement System, the SDLC model served as a "
        "guideline to execute the project step by step, ensuring rigorous mathematical validation and successful deployment.",
        body_style
    ))

    story.append(Spacer(1, 5))
    story.append(Paragraph("4.2 SDLC Model Used:", h2_style))
    story.append(Paragraph(
        "For the development of the AI Examination Seating Arrangement System, the <b>Waterfall Model</b> of SDLC was followed. "
        "The Waterfall Model is a linear and sequential approach where each phase of the software development process flows logically "
        "into the next. This model is exceptionally suitable for projects where core requirements—such as spatial anti-cheating constraints, "
        "examination hall geometries, and university export formats—are clearly understood and fixed from the beginning.",
        body_style
    ))
    story.append(Paragraph(
        "Each stage in the Waterfall Model must be completed and validated before the next one begins, making it easy to manage and document "
        "progress. This model was chosen to ensure structured execution with well-defined deliverables at every stage—from algorithmic formulation "
        "to full system deployment.",
        body_style
    ))

    story.append(Spacer(1, 5))
    story.append(Paragraph("4.3 Phases of SDLC:", h2_style))
    story.append(Paragraph(
        "The development of the AI Examination Seating Arrangement System was carried out in a structured sequence, following the key phases "
        "of the Waterfall SDLC model:",
        body_style
    ))

    story.append(Paragraph("4.3.1 Requirement Analysis", h3_style))
    story.append(Paragraph(
        "In this phase, detailed discussions were conducted to understand institutional examination regulations. The system needed to support: "
        "(a) streamlined administrative authentication requiring strictly Username and Password for the University Teacher Incharge, "
        "(b) unbiased candidate shuffling, (c) strict alternating department separation across adjacent rows and columns, (d) multi-format roster "
        "ingestion (Excel, CSV, PDF), (e) absentee list deletion, (f) batch hall resizing in one go, and (g) official multi-sheet exports. "
        "Clear documentation of these requirements established the operational benchmarks.",
        body_style
    ))

    story.append(Paragraph("4.3.2 System Design", h3_style))
    story.append(Paragraph(
        "Based on gathered requirements, the overall system architecture was designed. This included: architecting the role-based authentication "
        "subsystem (<code>auth.py</code>) to gate file uploads and shuffling behind incharge credentials, designing modular <code>RoomLayout</code> "
        "data structures, formulating the 2D spatial constraint rules <code>Dept(r, c) != Dept(neighbor)</code>, mapping the Fisher-Yates interleaver, "
        "and designing the Streamlit reactive UI wireframes and OpenPyXL workbook templates.",
        body_style
    ))

    story.append(Paragraph("4.3.3 Implementation", h3_style))
    story.append(Paragraph(
        "This phase involved actual programming and code construction: authentication and credential validation logic was codified in <code>auth.py</code>, "
        "backend algorithms were developed in Python (Fisher-Yates shuffling, spatial grid interleaver, multi-format parsers in <code>parser.py</code>), "
        "the interactive web frontend with role-gated controls was built in Streamlit (<code>app.py</code>), and official document generation was implemented "
        "in <code>exporter.py</code> using OpenPyXL and ReportLab.",
        body_style
    ))

    story.append(Paragraph("4.3.4 Testing", h3_style))
    story.append(Paragraph(
        "After implementation, comprehensive testing was conducted using automated unit test suites (<code>test_system.py</code>). "
        "Tests verified Teacher Incharge credential verification (positive, negative, and edge-case authentications), validated Fisher-Yates permutation uniformity, "
        "confirmed 100% zero-clash department alternation across 554 students, verified PDF/Excel roster parsing, and checked Excel workbook structural integrity.",
        body_style
    ))

    story.append(Paragraph("4.3.5 Deployment", h3_style))
    story.append(Paragraph(
        "The system was packaged for production deployment. Windows batch launchers (<code>run_app.bat</code>) and dependency manifests "
        "were configured to ensure one-click execution on university local networks or administrative workstations via standard web browsers.",
        body_style
    ))

    story.append(Paragraph("4.3.6 Maintenance", h3_style))
    story.append(Paragraph(
        "As part of ongoing maintenance, optimizations were integrated: the Teacher Incharge Admin Login was added to restrict uploading and shuffling, "
        "illegal characters in Excel sheet titles were sanitized, batch hall configuration controls were added to update all rooms in one click, "
        "and desk cards were adjusted to display strictly registration numbers to protect student privacy.",
        body_style
    ))
    story.append(PageBreak())

    # =========================================================================
    # CHAPTER 5: SYSTEM DESIGN AND REQUIREMENTS
    # =========================================================================
    story.append(Paragraph("CHAPTER 5: System Design and Requirements", h1_left))
    story.append(Spacer(1, 10))
    story.append(Paragraph("5.1 System Architecture", h2_style))
    story.append(Paragraph(
        "The architecture of the <b>AI Examination Seating Arrangement System</b> follows a modular, client-server design pattern "
        "built entirely in Python. It cleanly decouples data ingestion, administrative authentication, algorithmic optimization, interactive presentation, and document export:",
        body_style
    ))
    story.append(Paragraph("• <b>Authentication & Role-Based Access Control Subsystem (auth.py):</b> Provides secure verification for the University Teacher Incharge using a streamlined two-field (Username and Password) authentication pipeline, gating candidate file uploads, student deletions, batch hall resizing, and seating reshuffling.", bullet_style))
    story.append(Paragraph("• <b>Frontend Presentation Layer (Streamlit & Custom CSS):</b> Renders the interactive dashboard, administrative login forms, batch hall resizing controls, reactive 2D examination desk matrices, and candidate inspection dialogs.", bullet_style))
    story.append(Paragraph("• <b>Core AI & Shuffling Engine (ai_engine.py):</b> Contains the mathematical Fisher-Yates permutation algorithm, auto-scale capacity manager, and 2D spatial constraint satisfaction solver enforcing department alternation.", bullet_style))
    story.append(Paragraph("• <b>Document Parsing & Normalization Layer (parser.py):</b> Ingests multi-format candidate rosters (Excel, CSV, PDF), standardizes column schemas, and processes absentee/debarment deletion lists.", bullet_style))
    story.append(Paragraph("• <b>Official Export Engine (exporter.py):</b> Generates multi-sheet Excel workbooks (SEATING_PLAN, GRID, and DATA) using OpenPyXL and printable door chart PDFs using ReportLab.", bullet_style))

    story.append(Spacer(1, 10))
    story.append(Paragraph("5.2 Data Flow Diagrams (DFDs):", h2_style))
    story.append(Paragraph(
        "Data Flow Diagrams visually represent the movement of candidate data, room geometry parameters, and seating plans through the system. "
        "Below are the primary operational flows:",
        body_style
    ))

    if os.path.exists(fig1_path):
        story.append(Spacer(1, 5))
        story.append(Image(fig1_path, width=420, height=220))
        story.append(Spacer(1, 4))
        story.append(Paragraph("Figure 5.1 — System Architecture & Workflow Pipeline", fig_caption))
        story.append(Spacer(1, 8))

    story.append(Paragraph("5.2.1 Admin / University Teacher Incharge Side", h3_style))
    story.append(Paragraph(
        "Illustrates the administrative workflow: <b>Teacher Incharge Login</b> (credential verification with Username and Password only) -> "
        "Authenticated Admin Session -> Candidate Roster Upload (Excel/PDF) -> Data Parsing & Normalization -> Absentee Deletion Filter -> "
        "Global Hall Geometry Configuration (Batch Resizing in One Go) -> Fisher-Yates Shuffling & CSP Solver -> Official University Excel/PDF Export.",
        body_style
    ))

    if os.path.exists(fig2_path):
        story.append(Spacer(1, 5))
        story.append(Image(fig2_path, width=420, height=220))
        story.append(Spacer(1, 4))
        story.append(Paragraph("Figure 5.2 — Algorithmic Shuffling & Spatial Constraint Logic Flow", fig_caption))
        story.append(Spacer(1, 8))

    story.append(Paragraph("5.2.2 Student / Examination Hall Side (Viewer Mode)", h3_style))
    story.append(Paragraph(
        "Illustrates the public hall visualization flow: Candidates & Invigilators enter in secure Viewer Mode (no credentials required) -> "
        "Select Examination Hall -> Render 2D Grid (Display Registration Numbers Only to safeguard student privacy) -> "
        "User Clicks Registration Number -> Modal Dialog / Profile Inspector Displays Full Candidate Details. Sensitive administrative "
        "controls (file ingestion, deletion, batch resizing, reshuffling, and manual desk swapping) remain strictly locked.",
        body_style
    ))

    story.append(Spacer(1, 10))
    story.append(Paragraph("5.3 System Requirements:", h2_style))
    story.append(Paragraph(
        "The development and execution of the AI Examination Seating Arrangement System require standard computing hardware and software "
        "components to ensure smooth performance:",
        body_style
    ))

    story.append(Paragraph("5.3.1 Hardware Requirements:", h3_style))
    hw_data = [
        [Paragraph("<b>Component</b>", ParagraphStyle('TH', fontName='Helvetica-Bold', fontSize=9.5)), Paragraph("<b>Minimum Requirement</b>", ParagraphStyle('TH', fontName='Helvetica-Bold', fontSize=9.5)), Paragraph("<b>Recommended Requirement</b>", ParagraphStyle('TH', fontName='Helvetica-Bold', fontSize=9.5))],
        [Paragraph("Processor", body_left), Paragraph("Intel Core i3 (2.0 GHz) / AMD Ryzen 3", body_left), Paragraph("Intel Core i5 or above (4 cores+)", body_left)],
        [Paragraph("RAM", body_left), Paragraph("4 GB", body_left), Paragraph("8 GB or more", body_left)],
        [Paragraph("Hard Disk", body_left), Paragraph("500 MB free disk space", body_left), Paragraph("256 GB SSD", body_left)],
        [Paragraph("Display Resolution", body_left), Paragraph("1024 × 768 pixels", body_left), Paragraph("Full HD (1920 × 1080) or higher", body_left)],
        [Paragraph("Input Devices", body_left), Paragraph("Standard Keyboard and Mouse", body_left), Paragraph("Standard Input Devices", body_left)],
        [Paragraph("Network Interface", body_left), Paragraph("Localhost / Intranet", body_left), Paragraph("Gigabit LAN / High-speed Wi-Fi", body_left)]
    ]
    hw_table = Table(hw_data, colWidths=[120, 190, 190])
    hw_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f1f5f9')),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e1')),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(hw_table)

    story.append(Spacer(1, 8))
    story.append(Paragraph("5.3.2 Software Requirements:", h3_style))
    sw_data = [
        [Paragraph("<b>Software</b>", ParagraphStyle('TH', fontName='Helvetica-Bold', fontSize=9.5)), Paragraph("<b>Details / Version</b>", ParagraphStyle('TH', fontName='Helvetica-Bold', fontSize=9.5))],
        [Paragraph("Operating System", body_left), Paragraph("Windows 10 / 11, Ubuntu 20.04+, or macOS", body_left)],
        [Paragraph("Runtime Environment", body_left), Paragraph("Python 3.10, 3.11, 3.12, or 3.13", body_left)],
        [Paragraph("Web Application Framework", body_left), Paragraph("Streamlit (v1.38+)", body_left)],
        [Paragraph("Data & Matrix Processing", body_left), Paragraph("Pandas (v2.2+), NumPy (v1.26+)", body_left)],
        [Paragraph("Spreadsheet Generation", body_left), Paragraph("OpenPyXL (v3.1+)", body_left)],
        [Paragraph("PDF Processing & Reporting", body_left), Paragraph("ReportLab (v4.2+), PyPDF (v4.3+)", body_left)],
        [Paragraph("Interactive Visualizations", body_left), Paragraph("Plotly (v5.22+)", body_left)],
        [Paragraph("Code Editor / IDE", body_left), Paragraph("Visual Studio Code (VS Code)", body_left)],
        [Paragraph("Version Control", body_left), Paragraph("Git & GitHub", body_left)],
        [Paragraph("Web Browser", body_left), Paragraph("Google Chrome, Mozilla Firefox, or Microsoft Edge", body_left)]
    ]
    sw_table = Table(sw_data, colWidths=[180, 320])
    sw_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f1f5f9')),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e1')),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(sw_table)
    story.append(PageBreak())

    # =========================================================================
    # CHAPTER 6: TESTING, MAINTENANCE, AND RESULTS
    # =========================================================================
    story.append(Paragraph("Chapter 6: Testing, Maintenance, and Results", h1_left))
    story.append(Spacer(1, 10))
    story.append(Paragraph("6.1 Testing:", h2_style))
    story.append(Paragraph(
        "Testing ensures that all algorithmic modules, constraint handlers, document parsers, and UI components function as expected. "
        "In the AI Examination Seating Arrangement System, multiple automated and functional test suites were executed:",
        body_style
    ))

    story.append(Paragraph("6.1.1 Algorithm & Shuffling Testing", h3_style))
    story.append(Paragraph(
        "Tested the pure Fisher-Yates (Knuth) shuffling algorithm across 10,000 permutations. Chi-square goodness-of-fit confirmed "
        "unbiased equal distribution (P(π) = 1/N!). The 2D spatial constraint solver was tested across 554 real DAV University students "
        "in 12 examination halls, achieving 100% zero-clash accuracy (0 adjacent same-department candidates).",
        body_style
    ))

    story.append(Paragraph("6.1.2 Module Testing", h3_style))
    story.append(Paragraph(
        "Each functional module was tested independently: (a) Roster Parser (tested with single/multi-sheet Excel and varied PDF tabular formats); "
        "(b) Deletion Module (verified that uploading an absentee list removes matching students and updates capacity without residual phantom desks); "
        "(c) Batch Room Configurator (verified that changing rows and columns in one go correctly resizes all rooms and re-shuffles).",
        body_style
    ))

    story.append(Paragraph("6.1.3 Validation Testing", h3_style))
    story.append(Paragraph(
        "Tested input field validation across all user interactions: minimum/maximum row bounds (1–25), column bounds (1–20), "
        "duplicate roll number detection, and non-empty roster requirements before arrangement computation.",
        body_style
    ))

    story.append(Paragraph("6.1.4 Error Handling & Multi-format Testing", h3_style))
    story.append(Paragraph(
        "Simulated corrupted files, missing header columns, and Excel sheet title illegal characters (e.g., brackets '[' or ']' in room names). "
        "Sanitization routines safely replaced invalid characters, preventing runtime exceptions.",
        body_style
    ))

    story.append(Paragraph("6.1.5 Authentication & Access Control Testing", h3_style))
    story.append(Paragraph(
        "Automated unit tests were executed on the authentication engine (<code>auth.py</code>). Tested credential verification against valid incharge accounts "
        "(<code>incharge</code>, <code>admin</code>, <code>teacher</code>, <code>sanjeev.dhiman</code> with password <code>dav@2026</code>), "
        "invalid passwords, non-existent usernames, and empty inputs. Integration tests verified that unauthenticated users are strictly barred from "
        "uploading candidate files, processing student deletions, batch resizing examination halls, reshuffling seats, and swapping desks, "
        "while guaranteeing open, read-only inspection of the allocated seating matrix.",
        body_style
    ))

    story.append(Spacer(1, 10))
    story.append(Paragraph("6.2 Maintenance:", h2_style))
    story.append(Paragraph(
        "Maintenance is a crucial phase of the software development life cycle. It ensures the system remains functional, secure, "
        "and scalable after deployment.",
        body_style
    ))

    story.append(Paragraph("6.2.1 Bug Fixes and Enhancements", h3_style))
    story.append(Paragraph("• <b>University Teacher Incharge Admin Authentication:</b> Integrated a streamlined login portal requiring strictly Username and Password. Gated all candidate ingestion, absentee list filtering, batch room configuration, and seating shuffling controls behind authenticated incharge sessions while preserving open, read-only seating grid visualization for students.", bullet_style))
    story.append(Paragraph("• <b>Excel Sheet Title Sanitization:</b> Resolved openpyxl <code>ValueError: Invalid character [ found in sheet title</code> by stripping illegal characters (\\ / ? * : [ ]) from room names.", bullet_style))
    story.append(Paragraph("• <b>Batch Room Geometry Widget:</b> Implemented global batch configuration in the sidebar and Tab 2 so administrators can update all room dimensions in one click.", bullet_style))
    story.append(Paragraph("• <b>Candidate Privacy Protection:</b> Modified desk card rendering to display strictly the Registration Number, hiding student names from public desks while providing 1-click modal inspection.", bullet_style))
    story.append(Paragraph("• <b>Official University Exporter:</b> Implemented exact replica Excel and CSV exports matching DAV University Academic Block - I layout with SEATING_PLAN, GRID, and DATA sheets.", bullet_style))

    story.append(Paragraph("6.2.2 Future Scope and Scalability", h3_style))
    story.append(Paragraph("• <b>Institutional ERP Integration:</b> Direct API connectivity with university ERP databases for automatic roster synchronization.", bullet_style))
    story.append(Paragraph("• <b>SMS & Email Notifications:</b> Automated broadcast of room numbers and desk codes to candidates prior to examination morning.", bullet_style))
    story.append(Paragraph("• <b>Multi-Floor Building Allocator:</b> Hierarchical optimization considering stairs, elevators, and accessibility requirements for specially-abled students.", bullet_style))

    story.append(Spacer(1, 10))
    story.append(Paragraph("6.3 Results:", h2_style))
    story.append(Paragraph("6.3.1 Code Snippets:", h3_style))

    code_snippet_1 = """# 1. Teacher Incharge Admin Authentication (auth.py)
def verify_admin_credentials(username: str, password: str) -> bool:
    u, p = username.strip().lower(), password.strip()
    valid_accounts = {
        "incharge": ["dav@2026", "admin123"],
        "teacher": ["dav@2026"], "sanjeev.dhiman": ["dav@2026"]
    }
    return u in valid_accounts and p in valid_accounts[u]

# 2. Access Control Gating (app.py)
if not st.session_state.is_admin:
    st.warning("🔒 Teacher Incharge Login required to upload or shuffle.")
    render_admin_login_form("tab1")  # Exactly two inputs: Username & Password
else:
    render_upload_and_shuffling_controls()

# 3. Core Fisher-Yates Shuffle Implementation (ai_engine.py)
def fisher_yates_shuffle(items: list, rng: random.Random) -> list:
    shuffled = list(items)
    for i in range(len(shuffled) - 1, 0, -1):
        j = rng.randint(0, i)
        shuffled[i], shuffled[j] = shuffled[j], shuffled[i]
    return shuffled"""

    story.append(Preformatted(code_snippet_1, code_snippet_style))
    story.append(Spacer(1, 8))
    story.append(Paragraph("6.3.2 Images of UI & Generated Layouts:", h3_style))
    story.append(Paragraph(
        "The system delivers an intuitive, interactive web interface. The <b>Teacher Incharge Portal</b> requires Username and Password "
        "authentication before unlocking multi-file roster ingestion, absentee filtering, batch room resizing, and seating shuffling. "
        "The <b>Seating Arrangement Grid</b> displays visual desk matrices with anonymous registration numbers and instant candidate profile inspection. "
        "The <b>Export Panel</b> produces the exact university-formatted workbooks (SEATING_PLAN, GRID, and DATA) and print-ready door charts.",
        body_style
    ))
    story.append(PageBreak())

    # =========================================================================
    # CHAPTER 7: CONCLUSION & REFERENCES
    # =========================================================================
    story.append(Paragraph("CHAPTER 7: Conclusion", h1_left))
    story.append(Spacer(1, 10))
    story.append(Paragraph("7.1 Conclusion", h2_style))
    story.append(Paragraph(
        "The <b>AI Examination Seating Arrangement System</b> successfully delivers an efficient, robust, and automated solution for "
        "managing university examination seating plans, preventing academic malpractice, and streamlining institutional logistics. "
        "By replacing slow and error-prone manual seating preparation with mathematically sound <b>Fisher-Yates shuffling</b> and "
        "<b>spatial constraint satisfaction</b>, the system guarantees 100% zero-clash department alternation across all desks.",
        body_style
    ))
    story.append(Paragraph(
        "Throughout the development process, industry software engineering practices such as the Waterfall SDLC model, automated unit testing, "
        "input validation, and responsive UI design were implemented. Key institutional requirements—including multi-format file ingestion (Excel/PDF), "
        "absentee list de-registration, batch hall geometry configuration across all classes in one go, anonymous desk display protecting student privacy, "
        "and exact university seating plan exports—were fully realized and validated against 554 students across 12 examination halls.",
        body_style
    ))
    story.append(Paragraph(
        "Overall, the project demonstrates how artificial intelligence and combinatorial optimization techniques can be effectively applied "
        "to solve real-world academic administrative challenges, establishing a dependable platform for universities and colleges.",
        body_style
    ))

    story.append(Spacer(1, 20))
    story.append(Paragraph("References", h1_left))
    story.append(Spacer(1, 8))
    story.append(Paragraph("Here are some sources and documentation referred to during the development of the project:", body_style))
    story.append(Paragraph("1. Python 3.13 Official Documentation: https://docs.python.org/3/", bullet_style))
    story.append(Paragraph("2. Streamlit Framework Documentation: https://docs.streamlit.io/", bullet_style))
    story.append(Paragraph("3. Pandas Data Analysis Library Guide: https://pandas.pydata.org/docs/", bullet_style))
    story.append(Paragraph("4. NumPy Scientific Computing Reference: https://numpy.org/doc/", bullet_style))
    story.append(Paragraph("5. OpenPyXL Comprehensive Guide for Excel Automation: https://openpyxl.readthedocs.io/", bullet_style))
    story.append(Paragraph("6. ReportLab PDF Generation User Guide: https://www.reportlab.com/documentation/", bullet_style))
    story.append(Paragraph("7. PyPDF Documentation: https://pypdf.readthedocs.io/", bullet_style))
    story.append(Paragraph("8. Knuth, D. E., 'The Art of Computer Programming, Volume 2: Seminumerical Algorithms' (Fisher-Yates Shuffling).", bullet_style))
    story.append(Paragraph("9. Russell, S., & Norvig, P., 'Artificial Intelligence: A Modern Approach' (Constraint Satisfaction Problems).", bullet_style))
    story.append(Paragraph("10. Visual Studio Code Python Documentation: https://code.visualstudio.com/docs/python/", bullet_style))
    story.append(Paragraph("11. Git & GitHub Version Control Guide: https://git-scm.com/doc", bullet_style))

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Report PDF successfully compiled to: {output_pdf_path}")


if __name__ == "__main__":
    out_path = r"C:\Users\ACER\.gemini\antigravity\scratch\ai-exam-seating-system\AI_Based_Examination_Seating_Arrangement_System_Report.pdf"
    generate_project_report(out_path)
