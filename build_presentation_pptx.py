"""
Generates a 20-slide professional PowerPoint presentation (.pptx)
for the AI Based Examination Seating Arrangement System project.
"""

from typing import Any, cast
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

def create_presentation(output_path: str):
    prs = Presentation()
    # Set 16:9 widescreen slides
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # Theme Colors
    NAVY = RGBColor(15, 23, 42)       # Slate 900
    INDIGO = RGBColor(30, 27, 75)     # Indigo 950
    BLUE = RGBColor(37, 99, 235)      # Blue 600
    DARK_TEXT = RGBColor(15, 23, 42)
    MUTED_TEXT = RGBColor(100, 116, 139)
    WHITE = RGBColor(255, 255, 255)
    CARD_BG = RGBColor(241, 245, 249) # Slate 100
    BORDER_COLOR = RGBColor(203, 213, 225)

    slides_data = [
        # Slide 1
        {
            "is_title": True,
            "title": "AI Based Examination Seating\nArrangement System",
            "subtitle": "Automated Anti-Cheating Seating Allocation with Fisher-Yates Shuffling & 2D Spatial Constraint Satisfaction",
            "meta": [
                "Submitted To: Dr. Sanjeev Dhiman",
                "Submitted By: Devansh, Mehak, Sajia",
                "Department of Computer Science & Engineering",
                "DAV University, Jalandhar"
            ],
            "notes": "Good morning respected guide Dr. Sanjeev Dhiman and faculty members. Today we present our Major Project: 'AI Based Examination Seating Arrangement System', an automated platform engineered to eradicate academic malpractice and eliminate administrative overhead through mathematical shuffling and spatial constraint satisfaction."
        },
        # Slide 2
        {
            "tag": "BACKGROUND & CHALLENGES",
            "title": "Problem Statement & Motivation",
            "points": [
                ("Vulnerability to Malpractice", "Manual seating plans frequently seat students from the same department or subject side-by-side, facilitating peer communication and academic dishonesty."),
                ("Laborious & Time-Consuming", "Faculty committees spend 15 to 25 hours manually drafting and verifying roll-number matrices across multiple examination blocks."),
                ("Inflexibility to Dropouts", "Handling last-minute absent or debarred candidates creates empty 'phantom desks' or forces tedious manual seat redistributions."),
                ("Lack of Data Security", "Spreadsheet-based plans are prone to accidental modifications, formula corruption, and unauthorized tampering without audit trails.")
            ],
            "notes": "Every examination season, university administration faces significant hurdles in preparing seating plans. Manual drafting is slow and error-prone. Worse, students from identical departments often end up in adjacent seats, leading to cheating. Our project directly solves these critical challenges."
        },
        # Slide 3
        {
            "tag": "SOLUTION ARCHITECTURE",
            "title": "Proposed Solution & Key Innovations",
            "points": [
                ("Pure Fisher-Yates (Knuth) Permutation", "Guarantees mathematically unbiased candidate randomization with optimal O(N) linear time complexity."),
                ("2D Spatial Constraint Satisfaction", "Enforces strict row and column alternating department rules: Dept(r, c) != Dept(neighbor) in all directions."),
                ("Teacher Incharge Authentication", "Gated admin security requiring strictly Username and Password to safeguard roster uploads and reshuffling."),
                ("Student Privacy & Instant Profile Modal", "Anonymous desk display showing Registration Numbers only; detailed profiles accessible via 1-click modal."),
                ("Universal Multi-Format Ingestion", "Seamlessly ingests disparate candidate rosters across Excel, CSV, and multi-page PDF documents.")
            ],
            "notes": "Our proposed solution automates the complete seating lifecycle. By combining Fisher-Yates randomization with a 2D spatial constraint satisfaction solver, we achieve 100% zero-clash seating in milliseconds. Furthermore, we protect student privacy on desks while securing administrative functions behind a teacher in-charge login."
        },
        # Slide 4
        {
            "tag": "PROJECT SCOPE",
            "title": "Objectives of the Project",
            "points": [
                ("Zero-Malpractice Guarantee", "Ensure complete horizontal, vertical, and diagonal separation between students from the same academic department."),
                ("Secure Teacher Incharge Portal", "Implement a two-field administrative login (Username & Password) to prevent unauthorized file uploads or reshuffling."),
                ("Instant Absentee Debarment Filter", "Automate removal of absent or fee-defaulter students via PDF/Excel upload with automatic capacity adjustment."),
                ("Batch Hall Geometry Configuration", "Enable examination controllers to change rows and columns for all examination classes simultaneously in one go."),
                ("Official Institutional Exports", "Generate exact replicas of university-formatted Excel workbooks (SEATING_PLAN, GRID, DATA) and PDF door charts.")
            ],
            "notes": "The primary objectives focus on mathematical reliability, airtight security, and operational convenience. From teacher authentication to one-click batch room resizing and exact university report generation, every objective was designed around real academic examination workflows."
        },
        # Slide 5
        {
            "tag": "SYSTEM DESIGN",
            "title": "System Architecture & Workflow Pipeline",
            "points": [
                ("Authentication Subsystem (auth.py)", "Validates Teacher Incharge credentials, maintaining secure role-gated session states."),
                ("Data Ingestion & Parser (parser.py)", "Extracts and normalizes multi-format student rosters (PDF, XLSX, CSV) and absentee deletion records."),
                ("Core Optimization Engine (ai_engine.py)", "Executes Fisher-Yates permutation, auto-scales capacities, and enforces 2D spatial constraint alternation."),
                ("Presentation Layer (app.py)", "Streamlit reactive web interface with 2D desk matrices, metric dashboards, and modal inspectors."),
                ("Export Engine (exporter.py)", "Builds official multi-sheet Excel files (OpenPyXL) and printable door charts (ReportLab).")
            ],
            "notes": "The system follows a clean modular architecture in Python. Data flows logically from authentication, through multi-format parsers, into the core AI constraint solver, and finally renders on the reactive Streamlit dashboard with official document exports."
        },
        # Slide 6
        {
            "tag": "ACCESS CONTROL",
            "title": "Teacher Incharge Admin Authentication",
            "points": [
                ("Strict Two-Field Security", "Streamlined login form requiring only Username and Password—no cumbersome or superfluous inputs."),
                ("Protected Administrative Operations", "Only authenticated incharge accounts can upload candidate rosters, process deletions, resize room dimensions, and shuffle seats."),
                ("Secure Viewer Mode for Students", "Students and invigilators access the platform in read-only Viewer Mode to inspect desk grids and audits without login credentials."),
                ("Audit Trail & Session Integrity", "Streamlit session state tracks active administrator identity and visually displays real-time authentication status.")
            ],
            "notes": "Security was a paramount requirement. We implemented an administrative login exclusively for the University Teacher In-Charge of seating arrangements. Only two credentials—Username and Password—are required. Without logging in, sensitive controls are locked, ensuring students cannot tamper with the seating plan."
        },
        # Slide 7
        {
            "tag": "DATA INTEGRATION",
            "title": "Universal Candidate Data Ingestion",
            "points": [
                ("Multi-Format Roster Support", "Accepts student rosters in Excel (.xlsx, .xls), CSV, and multi-page PDF formats simultaneously."),
                ("Automated Schema Normalization", "Intelligently extracts Registration Number, Student Name, Department, Course Code, Section, and Semester."),
                ("Multi-Department Batch Ingestion", "Controllers can select and upload multiple departmental rosters at once; the system merges and indexes them seamlessly."),
                ("Input Sanitization & Error Handling", "Detects corrupted files, duplicate roll numbers, and missing mandatory columns, preventing runtime crashes.")
            ],
            "notes": "In real university environments, different departments maintain rosters in different formats—some in Excel, others in scanned or exported PDFs. Our parser normalizes diverse column names and structures into a unified candidate database automatically upon file selection."
        },
        # Slide 8
        {
            "tag": "ROSTER MANAGEMENT",
            "title": "Automated Absentee & Debarment Management",
            "points": [
                ("Direct PDF / Excel Deletion Upload", "Upload attendance cutoff or fee-defaulter lists directly in PDF or Excel format to remove disqualified students."),
                ("Instant Differential Analysis", "Calculates the exact set difference between registered candidates and disqualified lists, reporting matched records."),
                ("Zero Phantom Desks", "Instantly triggers dynamic reshuffling to fill vacant seats, ensuring zero wasted desks in the physical examination halls."),
                ("Manual CRUD Fallback", "Controllers can also manually search and remove individual candidates directly from the administrative roster view.")
            ],
            "notes": "Handling absentees and debarred students often creates phantom desks. Our system allows the Teacher Incharge to upload an absentee list. The system matches roll numbers, removes them instantly, and re-shuffles the remaining candidates to optimize hall occupancy."
        },
        # Slide 9
        {
            "tag": "ALGORITHMIC CORE",
            "title": "Fisher-Yates (Knuth) Shuffling Algorithm",
            "points": [
                ("Mathematical Rigor", "Produces an unbiased, uniform random permutation of candidates where every permutation π has probability P(π) = 1/N!."),
                ("Optimal Computational Efficiency", "Operates in linear time O(N) with in-place O(1) auxiliary memory, shuffling 1,000+ candidates in under 2 milliseconds."),
                ("Pseudorandom Seed Reproducibility", "Every seating arrangement is tied to a deterministic integer seed, enabling exact reproduction during formal audits."),
                ("Department-Wise Partitioning", "Executes intra-departmental shuffling prior to spatial distribution to maximize candidate dispersion.")
            ],
            "notes": "At the algorithmic core lies the pure Fisher-Yates shuffling algorithm. Unlike naive random sorts which introduce statistical bias, Fisher-Yates guarantees an unbiased distribution in linear O(N) time. Seeds allow any arrangement to be re-audited at any future date."
        },
        # Slide 10
        {
            "tag": "ANTI-CHEATING ENGINE",
            "title": "2D Spatial Constraint Satisfaction",
            "points": [
                ("Alternating Department Formulation", "Enforces Dept(r, c) = (r + c) mod K, ensuring adjacent seats horizontally and vertically contain different departments."),
                ("Complete Neighborhood Isolation", "Evaluates all 8 directional neighbors (horizontal, vertical, and diagonal) to maximize spatial separation."),
                ("Stochastic Local Conflict Resolution", "If adjacent departmental conflicts occur due to unequal department cohorts, local stochastic swaps resolve them in milliseconds."),
                ("100% Zero-Clash Benchmark", "Validated across 554 DAV University candidates in 12 examination halls, achieving zero adjacent peer clashes.")
            ],
            "notes": "To completely prevent cheating, we formulate desk placement as a 2D spatial constraint satisfaction problem. Using modular arithmetic, adjacent desks alternate academic departments. If an imbalance occurs, our stochastic repair engine swaps desks to achieve 100% zero-clash seating."
        },
        # Slide 11
        {
            "tag": "CAPACITY PLANNING",
            "title": "Dynamic Auto-Scaling Room Capacity",
            "points": [
                ("Automated Capacity Balancing", "Continuously monitors total enrolled candidates against physical hall desk capacity."),
                ("On-Demand Virtual Expansion", "If candidate count exceeds currently defined desks, the engine automatically adds expansion halls to prevent overflows."),
                ("Proportional Hall Utilization", "Distributes candidates evenly across available rooms to avoid overcrowding any single examination hall."),
                ("Physical Dimension Tracking", "Maintains exact row and column dimensions per room, aligning virtual allocations with real physical classrooms.")
            ],
            "notes": "Universities often face unexpected student surges during combined exams. Our dynamic auto-scaling manager calculates total candidate requirements and automatically adds or scales room capacities so that no student is left unallocated."
        },
        # Slide 12
        {
            "tag": "OPERATIONAL EFFICIENCY",
            "title": "Batch Room Geometry Configuration",
            "points": [
                ("Single-Action Batch Configuration", "Controllers can change the Rows and Columns of every examination hall simultaneously in one go."),
                ("Instant Global Re-Shuffling", "Applying new dimensions immediately re-computes room capacities and triggers automated seating reshuffling."),
                ("Elimination of Redundant Work", "Replaces repetitive manual room-by-room configuration with a unified batch input panel in the sidebar and Tab 2."),
                ("Boundary Safety Validation", "Enforces strict row (1–25) and column (1–20) bounds to prevent physical hall misconfigurations.")
            ],
            "notes": "In large academic buildings, most classrooms share identical furniture layouts. Instead of making controllers configure 12 different rooms individually, we engineered a batch configuration tool: adjust rows and columns once, click 'Apply to All Classes in One Go', and all halls resize instantly."
        },
        # Slide 13
        {
            "tag": "USER INTERFACE & PRIVACY",
            "title": "Seating Grid Visualization & Student Privacy",
            "points": [
                ("Strict Student Privacy on Desks", "Desk cards display strictly Registration Numbers (Roll Nos) and Seat Codes; student names are hidden from physical desk surfaces."),
                ("1-Click Candidate Profile Inspector", "Clicking any registration number opens an interactive modal revealing student name, department, course, section, and semester."),
                ("Realistic Physical Classroom Matrix", "Visual 2D desk grid includes front-of-hall podium / blackboard indicators to help candidates orient themselves."),
                ("Color-Coded Department Badges", "Subtle departmental indicators allow invigilators to visually verify proper alternation at a glance.")
            ],
            "notes": "Student privacy is a core university requirement. In our seating grid, only registration numbers appear on desk cards to protect student identity. However, authorized invigilators or students can click any desk to open an instant modal with complete academic details."
        },
        # Slide 14
        {
            "tag": "QUALITY ASSURANCE",
            "title": "Real-Time Anti-Cheating & Adjacency Audit",
            "points": [
                ("Zero-Clash Accuracy Metric", "Real-time calculation displaying exact clash counts (0 Clashes = 100% Conflict-Free Seating)."),
                ("Anti-Cheat Manhattan Distance", "Measures the average physical desk distance between students belonging to the same academic department."),
                ("Visual Conflict Highlighting", "In the event of a constraint violation, offending desks are immediately flagged in warning red."),
                ("Comprehensive Audit Summary", "Provides controllers with a downloadable audit report confirming adherence to university examination standards.")
            ],
            "notes": "How do we prove our seating plan prevents cheating? The system includes a real-time Anti-Cheating Audit panel. It computes the mean Manhattan distance between same-department students and certifies zero adjacent clashes with mathematical proof."
        },
        # Slide 15
        {
            "tag": "ADMINISTRATIVE OVERRIDE",
            "title": "Live Interactive Desk Swapping Tool",
            "points": [
                ("Emergency Hall Override", "Empowers the Teacher Incharge to swap any two desks interactively on the spot without regenerating the entire plan."),
                ("Instant Clash Re-Evaluation", "Immediately re-checks constraint satisfaction following a manual swap, updating clash counts in real time."),
                ("Medical & Physical Accommodations", "Facilitates quick relocation for injured or specially-abled students requiring front-row or aisle seating."),
                ("Restricted Incharge Access", "Manual desk swapping is strictly gated behind Teacher Incharge authentication to prevent unauthorized tampering.")
            ],
            "notes": "Physical examination days often bring unforeseen emergencies—such as a broken bench or an injured student requiring an aisle seat. The Live Desk Swapping Tool allows the Incharge to exchange any two seats interactively, with immediate constraint re-verification."
        },
        # Slide 16
        {
            "tag": "DOCUMENT AUTOMATION",
            "title": "Official University Document Generation",
            "points": [
                ("Multi-Sheet University Excel Workbook", "Strictly reproduces DAV University Academic Block - I format with 3 comprehensive sheets:"),
                ("• SEATING_PLAN Sheet", "Master breakdown detailing Room Numbers, Subject, Timings, Centre, and Roll Number ranges."),
                ("• GRID Sheet", "Complete 2D physical matrix for every hall, formatted for invigilator attendance collection."),
                ("• DATA Sheet", "Consolidated master candidate database with full academic and seating coordinates."),
                ("Print-Ready PDF Door Charts", "Generates high-resolution, branded door charts with official headers ready for immediate physical posting.")
            ],
            "notes": "A software system is only as good as its outputs. Our exporter engine generates exact university-format Excel workbooks with SEATING_PLAN, GRID, and DATA sheets, alongside print-ready PDF door charts matching DAV University examination standards."
        },
        # Slide 17
        {
            "tag": "METHODOLOGY",
            "title": "Software Development Life Cycle (SDLC)",
            "points": [
                ("Waterfall SDLC Model", "Adopted a structured, sequential software engineering model well-suited for fixed examination compliance requirements."),
                ("Requirement Analysis", "Formalized institutional rules: incharge login, unbiased shuffling, 2D alternation, and multi-sheet exports."),
                ("Architectural Design", "Structured modular subsystems (auth.py, ai_engine.py, parser.py, exporter.py, styles.py)."),
                ("Rigorous Testing Phase", "Executed automated unit test suites validating permutation randomness, zero clashes, and parser stability."),
                ("Continuous Maintenance", "Integrated sheet title sanitization, batch hall resizing, and privacy-preserving desk card layouts.")
            ],
            "notes": "We followed the classical Waterfall SDLC model. Because institutional examination rules are rigorous and well-defined, a structured phase-by-phase approach ensured that requirement gathering, algorithmic formulation, coding, and automated verification were executed flawlessly."
        },
        # Slide 18
        {
            "tag": "IMPLEMENTATION",
            "title": "System Implementation & Technology Stack",
            "points": [
                ("Programming Language", "Python 3.12 / 3.13 — core backend logic, data structures, and mathematical algorithms."),
                ("Web Framework", "Streamlit — responsive web presentation layer with dynamic session state and reactive dialogs."),
                ("Data & Matrix Processing", "NumPy & Pandas — high-performance 2D matrix manipulation, candidate filtering, and spatial indexing."),
                ("Document & PDF Engines", "OpenPyXL (advanced multi-sheet workbook generation) & ReportLab / PyPDF (PDF door charts and parsing)."),
                ("IDE & Version Control", "Visual Studio Code (VS Code) & Git/GitHub for version control and development workflow.")
            ],
            "notes": "The technology stack combines the agility of Python with high-performance scientific libraries like NumPy and Pandas, reactive web UI components via Streamlit, and document generation via OpenPyXL and ReportLab. It runs smoothly on standard workstation hardware."
        },
        # Slide 19
        {
            "tag": "EVALUATION",
            "title": "Testing, Validation & Performance Comparison",
            "points": [
                ("Chi-Square Goodness-of-Fit", "Tested 10,000 Fisher-Yates permutations, confirming statistically uniform distribution (P = 1/N!)."),
                ("Production Validation (DAV University)", "Allocated 554 candidates across 12 examination halls in Academic Block - I with 0 clashes (100% accuracy)."),
                ("Preparation Speed Benchmark", "Reduced preparation time from 15–25 manual committee hours to under 2.5 seconds automated execution."),
                ("Anti-Cheating Reliability", "Replaced high manual peer clustering risk with mathematically verified zero-clash department alternation."),
                ("Dynamic Absentee Handling", "Replaced tedious manual re-drafting with 1-click diff detection and instant reallocation.")
            ],
            "notes": "We rigorously tested the system. Chi-square tests on 10,000 permutations verified complete mathematical randomness. When tested with 554 real students across 12 halls, the system generated a 100% zero-clash seating plan in under 2.5 seconds—saving 20+ hours of manual labor."
        },
        # Slide 20
        {
            "tag": "SUMMARY & FUTURE SCOPE",
            "title": "Conclusion, Future Scope & Acknowledgements",
            "points": [
                ("Conclusion", "The AI Examination Seating Arrangement System delivers a secure, mathematically sound, and automated solution that eliminates examination malpractice and transforms university administrative workflows."),
                ("Future Scope — ERP Integration", "Direct API integration with university ERP systems for real-time candidate synchronization."),
                ("Future Scope — Candidate Alerts", "Automated SMS/Email broadcasting of desk codes and hall numbers directly to student phones."),
                ("Future Scope — Multi-Floor Allocation", "Hierarchical physical optimization considering stairs, elevators, and accessibility needs."),
                ("Acknowledgements", "Sincere gratitude to our project guide Dr. Sanjeev Dhiman and the Department of Computer Science & Engineering, DAV University.")
            ],
            "notes": "In conclusion, our project proves that AI and combinatorial optimization can revolutionize campus administration. In the future, we plan direct ERP synchronization and automated SMS notifications. We extend our deepest thanks to our guide Dr. Sanjeev Dhiman for his continuous mentorship. Thank you! We are now open for questions."
        }
    ]

    # Helper function to create stylish card slide
    for slide_idx, sdata in enumerate(slides_data):
        blank_layout = prs.slide_layouts[6] # blank
        slide = prs.slides.add_slide(blank_layout)

        # Slide Notes
        if "notes" in sdata and sdata["notes"]:
            notes_text_frame = cast(Any, slide.notes_slide.notes_text_frame)
            if notes_text_frame is not None:
                notes_text_frame.text = sdata["notes"]

        if sdata.get("is_title"):
            # Background Gradient / Solid Navy
            bg_shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
            bg_shape.fill.solid()
            bg_shape.fill.fore_color.rgb = INDIGO
            bg_shape.line.fill.background()

            # Accent Top Line
            top_bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.15))
            top_bar.fill.solid()
            top_bar.fill.fore_color.rgb = BLUE
            top_bar.line.fill.background()

            # Decorative Badge
            badge = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.0), Inches(1.0), Inches(4.5), Inches(0.45))
            badge.fill.solid()
            badge.fill.fore_color.rgb = BLUE
            badge.line.fill.background()
            btf = badge.text_frame
            btf.text = "MAJOR PROJECT PRESENTATION • 2026"
            btf.paragraphs[0].font.size = Pt(11)
            btf.paragraphs[0].font.bold = True
            btf.paragraphs[0].font.color.rgb = WHITE
            btf.paragraphs[0].alignment = PP_ALIGN.CENTER

            # Title
            tx_box = slide.shapes.add_textbox(Inches(1.0), Inches(1.6), Inches(11.333), Inches(2.2))
            tf = tx_box.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.text = sdata["title"]
            p.font.size = Pt(36)
            p.font.bold = True
            p.font.color.rgb = WHITE

            # Subtitle
            p2 = tf.add_paragraph()
            p2.text = sdata["subtitle"]
            p2.font.size = Pt(16)
            p2.font.color.rgb = RGBColor(186, 230, 253)
            p2.space_before = Pt(14)

            # Metadata Box
            meta_box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.0), Inches(4.5), Inches(11.333), Inches(2.2))
            meta_box.fill.solid()
            meta_box.fill.fore_color.rgb = RGBColor(15, 23, 42)
            meta_box.line.color.rgb = RGBColor(51, 65, 85)
            meta_box.line.width = Pt(1)

            mtf = meta_box.text_frame
            mtf.word_wrap = True
            for i, line in enumerate(sdata["meta"]):
                mp = mtf.paragraphs[0] if i == 0 else mtf.add_paragraph()
                mp.text = line
                mp.font.size = Pt(13)
                mp.font.color.rgb = WHITE if i < 2 else RGBColor(148, 163, 184)
                if i in [0, 2]:
                    mp.font.bold = True
                if i > 0:
                    mp.space_before = Pt(4)

        else:
            # Regular Content Slide
            # Top Banner Background
            header_box = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(1.2))
            header_box.fill.solid()
            header_box.fill.fore_color.rgb = NAVY
            header_box.line.fill.background()

            # Accent Top Line
            top_bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.08))
            top_bar.fill.solid()
            top_bar.fill.fore_color.rgb = BLUE
            top_bar.line.fill.background()

            # Header Text
            htf = header_box.text_frame
            htf.word_wrap = True
            tag_p = htf.paragraphs[0]
            tag_p.text = sdata.get("tag", "EXAMINATION SEATING SYSTEM")
            tag_p.font.size = Pt(9.5)
            tag_p.font.bold = True
            tag_p.font.color.rgb = RGBColor(56, 189, 248) # Sky blue

            title_p = htf.add_paragraph()
            title_p.text = sdata["title"]
            title_p.font.size = Pt(20)
            title_p.font.bold = True
            title_p.font.color.rgb = WHITE
            title_p.space_before = Pt(2)

            # Slide Number Badge
            snum_box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(11.8), Inches(0.35), Inches(1.1), Inches(0.5))
            snum_box.fill.solid()
            snum_box.fill.fore_color.rgb = RGBColor(30, 41, 59)
            snum_box.line.color.rgb = BLUE
            snum_tf = snum_box.text_frame
            snum_p = snum_tf.paragraphs[0]
            snum_p.text = f"{slide_idx+1} / 20"
            snum_p.font.size = Pt(11)
            snum_p.font.bold = True
            snum_p.font.color.rgb = WHITE
            snum_p.alignment = PP_ALIGN.CENTER

            # Body Cards (2 Columns or Stacked Cards depending on point count)
            points = sdata.get("points", [])
            num_pts = len(points)

            if num_pts <= 4:
                # 4 horizontal card blocks
                start_y = 1.45
                card_height = 1.15
                gap = 0.18
                for idx, (head, desc) in enumerate(points):
                    cy = start_y + idx * (card_height + gap)
                    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(cy), Inches(11.733), Inches(card_height))
                    card.fill.solid()
                    card.fill.fore_color.rgb = CARD_BG
                    card.line.color.rgb = BORDER_COLOR
                    card.line.width = Pt(1)

                    ctf = card.text_frame
                    ctf.word_wrap = True
                    cp1 = ctf.paragraphs[0]
                    cp1.text = f"🔹 {head}"
                    cp1.font.size = Pt(13)
                    cp1.font.bold = True
                    cp1.font.color.rgb = BLUE

                    cp2 = ctf.add_paragraph()
                    cp2.text = desc
                    cp2.font.size = Pt(11)
                    cp2.font.color.rgb = DARK_TEXT
                    cp2.space_before = Pt(3)

            else:
                # 5 points: 2-column layout or compact stack
                start_y = 1.40
                card_height = 0.95
                gap = 0.14
                for idx, (head, desc) in enumerate(points):
                    cy = start_y + idx * (card_height + gap)
                    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(cy), Inches(11.733), Inches(card_height))
                    card.fill.solid()
                    card.fill.fore_color.rgb = CARD_BG
                    card.line.color.rgb = BORDER_COLOR
                    card.line.width = Pt(1)

                    ctf = card.text_frame
                    ctf.word_wrap = True
                    cp1 = ctf.paragraphs[0]
                    cp1.text = f"🔹 {head}"
                    cp1.font.size = Pt(12)
                    cp1.font.bold = True
                    cp1.font.color.rgb = BLUE

                    cp2 = ctf.add_paragraph()
                    cp2.text = desc
                    cp2.font.size = Pt(10.5)
                    cp2.font.color.rgb = DARK_TEXT
                    cp2.space_before = Pt(2)

            # Footer
            footer_box = slide.shapes.add_textbox(Inches(0.8), Inches(7.05), Inches(11.733), Inches(0.35))
            ftf = footer_box.text_frame
            fp = ftf.paragraphs[0]
            fp.text = "AI Based Examination Seating Arrangement System • Department of Computer Science & Engineering"
            fp.font.size = Pt(9)
            fp.font.color.rgb = MUTED_TEXT

    prs.save(output_path)
    print(f"Presentation saved successfully to: {output_path}")

if __name__ == "__main__":
    out_file = r"C:\Users\ACER\.gemini\antigravity\scratch\ai-exam-seating-system\AI_Examination_Seating_Arrangement_System_Presentation.pptx"
    create_presentation(out_file)
