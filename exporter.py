"""
Export and reporting engine for AI-Based Examination Seating Arrangement System.
Generates publication-quality PDF seating plans, printable desk slips,
and comprehensive multi-sheet Excel workbooks.
"""

import io
from typing import Any, Dict, Optional, cast
import pandas as pd
import openpyxl
from openpyxl.styles import Font, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from reportlab.lib.pagesizes import letter, landscape
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors


def export_seating_to_excel(allocation_result: Dict[str, Any]) -> bytes:
    """
    Generate a formatted multi-sheet Excel file containing:
    1. Master Seating Roster
    2. Room-wise Grid Matrix
    3. Departmental Distribution Summary
    """
    rooms = allocation_result.get("rooms", {})
    output = io.BytesIO()

    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        # 1. Master List
        master_rows = []
        for r_data in rooms.values():
            grid = r_data["grid"]
            room = r_data["layout"]
            rows, cols = grid.shape
            for r in range(rows):
                for c in range(cols):
                    seat = grid[r, c]
                    seat_code = f"R{r+1}-C{c+1}"
                    if seat is not None and isinstance(seat, dict):
                        master_rows.append({
                            "Room ID": room.name,
                            "Seat Code": seat_code,
                            "Row": r + 1,
                            "Column": c + 1,
                            "Roll Number": seat.get("roll_no", ""),
                            "Student Name": seat.get("name", ""),
                            "Department": seat.get("department", ""),
                            "Subject": seat.get("subject", ""),
                            "Semester": seat.get("semester", "")
                        })
                    else:
                        master_rows.append({
                            "Room ID": room.name,
                            "Seat Code": seat_code,
                            "Row": r + 1,
                            "Column": c + 1,
                            "Roll Number": "VACANT",
                            "Student Name": "VACANT",
                            "Department": "-",
                            "Subject": "-",
                            "Semester": "-"
                        })

        df_master = pd.DataFrame(master_rows)
        df_master.to_excel(writer, sheet_name="Master Seating", index=False)

        # 2. Room Grids
        for r_data in rooms.values():
            grid = r_data["grid"]
            room = r_data["layout"]
            rows, cols = grid.shape

            grid_matrix = []
            for r in range(rows):
                row_cells = []
                for c in range(cols):
                    seat = grid[r, c]
                    if seat:
                        cell_text = f"{seat.get('roll_no')} ({seat.get('department')})"
                    else:
                        cell_text = "[ EMPTY ]"
                    row_cells.append(cell_text)
                grid_matrix.append(row_cells)

            df_grid = pd.DataFrame(
                grid_matrix,
                index=[f"Row {r+1}" for r in range(rows)],
                columns=[f"Col {c+1}" for c in range(cols)]
            )
            # Sheet names max 31 chars and cannot contain: \ / ? * : [ ]
            import re
            clean_name = re.sub(r'[\\/*?:\[\]]', '_', str(room.name)).strip()
            safe_sheet_name = f"Grid_{clean_name}"[:31]
            df_grid.to_excel(writer, sheet_name=safe_sheet_name)

        # 3. Department Summary
        occupied_students = [r for r in master_rows if r["Roll Number"] != "VACANT"]
        if occupied_students:
            df_occ = pd.DataFrame(occupied_students)
            dept_summary = df_occ.groupby(["Room ID", "Department"]).size().reset_index(name="Total Candidates")
            dept_summary.to_excel(writer, sheet_name="Dept Breakdown", index=False)

    output.seek(0)
    return output.getvalue()


def export_seating_to_pdf(allocation_result: Dict[str, Any], exam_title: str = "SEMESTER EXAMINATION") -> bytes:
    """
    Generate professional printable PDF Examination Seating Plan using ReportLab.
    Includes visual grid, room statistics, student roster, and invigilator signature.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=landscape(letter),
        leftMargin=28,
        rightMargin=28,
        topMargin=28,
        bottomMargin=28
    )
    elements = []
    styles = getSampleStyleSheet()

    header_style = ParagraphStyle(
        'HeaderTitle',
        parent=styles['Heading1'],
        fontSize=18,
        leading=22,
        textColor=colors.HexColor("#0f172a"),
        alignment=1, # Center
        fontName='Helvetica-Bold'
    )
    sub_style = ParagraphStyle(
        'HeaderSub',
        parent=styles['Normal'],
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#475569"),
        alignment=1
    )
    meta_style = ParagraphStyle(
        'MetaStyle',
        parent=styles['Normal'],
        fontSize=9,
        leading=12,
        textColor=colors.HexColor("#334155")
    )
    cell_style = ParagraphStyle(
        'GridCell',
        parent=styles['Normal'],
        fontSize=8,
        leading=10,
        alignment=1,
        fontName='Helvetica'
    )

    rooms = allocation_result.get("rooms", {})
    first_room = True

    for r_data in rooms.values():
        if not first_room:
            elements.append(PageBreak())
        first_room = False

        room = r_data["layout"]
        grid = r_data["grid"]
        rows, cols = grid.shape

        # Main Title
        elements.append(Paragraph(exam_title.upper(), header_style))
        elements.append(Paragraph("AI-OPTIMIZED EXAMINATION SEATING PLAN (FISHER-YATES + CSP)", sub_style))
        elements.append(Spacer(1, 10))

        # Room Meta Block
        occupied_count = sum(1 for r in range(rows) for c in range(cols) if grid[r, c] is not None)
        meta_table_data = [
            [
                Paragraph(f"<b>HALL / ROOM:</b> {room.name}", meta_style),
                Paragraph(f"<b>GRID GEOMETRY:</b> {rows} Rows × {cols} Columns", meta_style),
                Paragraph(f"<b>CAPACITY:</b> {occupied_count} / {room.total_seats} Candidates", meta_style),
                Paragraph(f"<b>STATUS:</b> Clashes: {r_data.get('clash_count', 0)}", meta_style)
            ]
        ]
        meta_table = Table(meta_table_data, colWidths=[200, 180, 180, 140])
        meta_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#f1f5f9")),
            ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#cbd5e1")),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))
        elements.append(meta_table)
        elements.append(Spacer(1, 12))

        # Blackboard / Front of Hall indicator
        board_data = [[Paragraph("<<< FRONT OF EXAMINATION HALL / PODIUM / BLACKBOARD >>>", ParagraphStyle(
            'Board', parent=styles['Normal'], fontSize=8, leading=10, textColor=colors.whitesmoke, alignment=1, fontName='Helvetica-Bold'
        ))]]
        board_table = Table(board_data, colWidths=[700])
        board_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#1e293b")),
            ('TOPPADDING', (0, 0), (-1, -1), 3),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ]))
        elements.append(board_table)
        elements.append(Spacer(1, 8))

        # 2D Grid visual representation
        col_width = max(40, min(100, 700 / max(cols, 1)))
        grid_data = []
        for r in range(rows):
            row_items = []
            for c in range(cols):
                seat = grid[r, c]
                seat_num = f"R{r+1}C{c+1}"
                if seat:
                    roll = seat.get("roll_no", "")
                    dept = seat.get("department", "")
                    cell_html = f"<b>{seat_num}</b><br/>{roll}<br/><b>[{dept}]</b>"
                else:
                    cell_html = f"<b>{seat_num}</b><br/><i>EMPTY</i>"
                row_items.append(Paragraph(cell_html, cell_style))
            grid_data.append(row_items)

        grid_table = Table(grid_data, colWidths=[col_width] * cols)
        grid_table.setStyle(TableStyle([
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#94a3b8")),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#ffffff")),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ]))
        elements.append(grid_table)
        elements.append(Spacer(1, 15))

        # Signature Footer
        sig_data = [
            [
                Paragraph("<b>Invigilator 1 Signature:</b> ___________________", meta_style),
                Paragraph("<b>Invigilator 2 Signature:</b> ___________________", meta_style),
                Paragraph("<b>Chief Superintendent:</b> ___________________", meta_style)
            ]
        ]
        sig_table = Table(sig_data, colWidths=[240, 240, 220])
        elements.append(KeepTogether([sig_table]))

    doc.build(elements)
    buffer.seek(0)
    return buffer.getvalue()


def export_college_format_excel(allocation_result: Dict[str, Any], exam_meta: Optional[Dict[str, str]] = None) -> bytes:
    """
    Generate an Excel workbook formatted EXACTLY like the official DAV University Seating Plan:
    1. Sheet 'SEATING_PLAN': Official Room-wise Aisle (Row 1..N) Seating Plan
       with Block, Session, Date, Program, Course Code, Section, Bench numbering,
       student registration numbers, course breakdown count, and room total.
    2. Sheet 'GRID': Collection Sheet / Room matrix summary of Subject & Section vs Room.
    3. Sheet 'DATA': Candidate Master Roster with seat assignments.
    """
    meta = exam_meta or {}
    center_name = meta.get("center_name", "Academic Block - I (C-1)")
    session_str = meta.get("session_str", "Morning : 10:00 AM - 11:30 AM")
    exam_date = meta.get("exam_date", "2026-07-03")
    exam_name = meta.get("exam_name", "DAV University Semester Examination")

    rooms = allocation_result.get("rooms", {})
    wb = openpyxl.Workbook()

    # Define reusable fonts & styles matching the original college workbook
    f_header_title = Font(name="Calibri", size=15, bold=True, color="000000")
    f_bold_12 = Font(name="Calibri", size=12, bold=True, color="000000")
    f_reg_12 = Font(name="Calibri", size=12, bold=False, color="000000")
    f_bold_11 = Font(name="Calibri", size=11, bold=True, color="000000")
    f_bold_10 = Font(name="Calibri", size=10, bold=True, color="000000")

    align_center = Alignment(horizontal="center", vertical="center", wrap_text=True)
    align_left = Alignment(horizontal="left", vertical="center", wrap_text=True)
    align_right = Alignment(horizontal="right", vertical="center")

    thin_border = Border(
        left=Side(style='thin', color='A0AEC0'),
        right=Side(style='thin', color='A0AEC0'),
        top=Side(style='thin', color='A0AEC0'),
        bottom=Side(style='thin', color='A0AEC0')
    )
    top_bottom_border = Border(
        top=Side(style='thin', color='000000'),
        bottom=Side(style='thin', color='000000')
    )

    # -------------------------------------------------------------
    # SHEET 1: SEATING_PLAN
    # -------------------------------------------------------------
    ws_plan = cast(Any, wb.active)
    ws_plan.title = "SEATING_PLAN"
    ws_plan.views.sheetView[0].showGridLines = True

    # Column widths setup
    ws_plan.column_dimensions['A'].width = 4.5
    for c_idx in range(12):
        col_letter = get_column_letter(2 + 2 * c_idx)
        spacer_letter = get_column_letter(3 + 2 * c_idx)
        ws_plan.column_dimensions[col_letter].width = 16.5
        ws_plan.column_dimensions[spacer_letter].width = 2.5

    cur_row = 1

    for r_info in rooms.values():
        layout = r_info["layout"]
        grid = r_info["grid"]
        r_rows, r_cols = grid.shape
        max_col_idx = 2 * r_cols

        # 1. Header Row 1: Room No. | Center & Session | Date
        ws_plan.cell(row=cur_row, column=1, value="Room No.").font = f_bold_12
        ws_plan.merge_cells(start_row=cur_row, start_column=1, end_row=cur_row, end_column=2)

        # Center Title
        c_title = ws_plan.cell(row=cur_row, column=4, value=f"{center_name}\n{session_str}")
        c_title.font = f_header_title
        c_title.alignment = align_center
        title_end_col = max(8, min(max_col_idx, 10))
        ws_plan.merge_cells(start_row=cur_row, start_column=4, end_row=cur_row + 1, end_column=title_end_col)

        # Date Label
        date_col = max(title_end_col + 1, max_col_idx)
        ws_plan.cell(row=cur_row, column=date_col, value="Date").font = f_bold_12
        ws_plan.merge_cells(start_row=cur_row, start_column=date_col, end_row=cur_row, end_column=date_col + 2)

        # 2. Header Row 2: Room Name | Date Value
        ws_plan.cell(row=cur_row + 1, column=1, value=layout.name).font = f_bold_12
        ws_plan.merge_cells(start_row=cur_row + 1, start_column=1, end_row=cur_row + 1, end_column=2)

        c_date_val = ws_plan.cell(row=cur_row + 1, column=date_col, value=str(exam_date))
        c_date_val.font = f_reg_12
        ws_plan.merge_cells(start_row=cur_row + 1, start_column=date_col, end_row=cur_row + 1, end_column=date_col + 2)

        # 3. Collect Column Metadatas (Program, Course, Section)
        col_programs = []
        col_courses = []
        col_sections = []

        for c in range(r_cols):
            occupied = [grid[r, c] for r in range(r_rows) if grid[r, c] is not None]
            if occupied:
                # Programs
                progs = []
                for s in occupied:
                    p = s.get("program_name") or s.get("department", "")
                    if p and p not in progs:
                        progs.append(p)
                col_programs.append(" / ".join(progs) if progs else "General")

                # Course codes
                courses = []
                for s in occupied:
                    cc = s.get("course_code") or s.get("subject", "")
                    if cc and cc not in courses:
                        courses.append(cc)
                col_courses.append(" / ".join(courses) if courses else "-")

                # Sections
                secs = []
                for s in occupied:
                    sc = s.get("section", "")
                    if sc and sc not in secs:
                        secs.append(sc)
                col_sections.append(" / ".join(secs) if secs else "-")
            else:
                col_programs.append("")
                col_courses.append("")
                col_sections.append("")

        # Row 3: Program Names
        r3 = cur_row + 2
        for c in range(r_cols):
            cell = ws_plan.cell(row=r3, column=2 + 2 * c, value=col_programs[c])
            cell.font = f_bold_10
            cell.alignment = align_left

        # Row 4: Course Codes
        r4 = cur_row + 3
        for c in range(r_cols):
            cell = ws_plan.cell(row=r4, column=2 + 2 * c, value=col_courses[c])
            cell.font = f_bold_11
            cell.alignment = align_left

        # Row 5: Sections
        r5 = cur_row + 4
        for c in range(r_cols):
            cell = ws_plan.cell(row=r5, column=2 + 2 * c, value=col_sections[c])
            cell.font = f_bold_11
            cell.alignment = align_left

        # Row 6: Row Labels (Row 1, Row 2, etc.)
        r6 = cur_row + 5
        for c in range(r_cols):
            cell = ws_plan.cell(row=r6, column=2 + 2 * c, value=f"Row {c + 1}")
            cell.font = f_bold_11
            cell.alignment = align_center
            cell.border = top_bottom_border

        # Rows 7 to 7 + r_rows - 1: Desks & Students
        for r in range(r_rows):
            grid_r = cur_row + 6 + r
            # Desk Number
            d_cell = ws_plan.cell(row=grid_r, column=1, value=r + 1)
            d_cell.font = f_bold_11
            d_cell.alignment = align_center
            d_cell.border = thin_border

            for c in range(r_cols):
                seat = grid[r, c]
                col_pos = 2 + 2 * c
                val = str(seat.get("roll_no", "")) if seat else ""
                s_cell = ws_plan.cell(row=grid_r, column=col_pos, value=val)
                s_cell.font = f_reg_12
                s_cell.alignment = align_center
                s_cell.border = thin_border

        # Footer Row 1: Summary of Courses
        rf1 = cur_row + 6 + r_rows
        # Compute count per (course_code, section) in this hall
        course_sec_counts: Dict[str, Dict[str, int]] = {}
        hall_occupied_total = 0
        for r in range(r_rows):
            for c in range(r_cols):
                seat = grid[r, c]
                if seat:
                    hall_occupied_total += 1
                    cc = seat.get("course_code") or seat.get("subject", "GEN")
                    sc = seat.get("section", "A")
                    if cc not in course_sec_counts:
                        course_sec_counts[cc] = {}
                    course_sec_counts[cc][sc] = course_sec_counts[cc].get(sc, 0) + 1

        # Format summaries e.g. CST304(C04A-33)
        summary_strings = []
        for cc, s_dict in course_sec_counts.items():
            tot_c = sum(s_dict.values())
            sec_parts = "; ".join([f"{sec}-{cnt}" for sec, cnt in s_dict.items()])
            summary_strings.append(f"{cc}({sec_parts}) = {tot_c}")

        if summary_strings:
            # Place course 1 under col 1 (B)
            c1_cell = ws_plan.cell(row=rf1, column=1, value=summary_strings[0])
            c1_cell.font = f_bold_10
            ws_plan.merge_cells(start_row=rf1, start_column=1, end_row=rf1, end_column=min(4, max_col_idx))

            if len(summary_strings) > 1:
                # Place course 2 under col 3 or 4
                c2_col = min(5, max_col_idx)
                c2_cell = ws_plan.cell(row=rf1, column=c2_col, value=summary_strings[1])
                c2_cell.font = f_bold_10
                ws_plan.merge_cells(start_row=rf1, start_column=c2_col, end_row=rf1, end_column=min(c2_col + 3, max_col_idx))

        # Footer Row 2: Room Total
        rf2 = rf1 + 2
        tot_col = max(2, max_col_idx)
        tot_cell = ws_plan.cell(row=rf2, column=tot_col, value=f"Total = {hall_occupied_total}")
        tot_cell.font = f_bold_11
        tot_cell.alignment = align_right

        # Step forward for next room block (rows + headers + footers + 2 blank rows)
        cur_row = rf2 + 2

    # -------------------------------------------------------------
    # SHEET 2: GRID (Collection Sheet / Summary Matrix)
    # -------------------------------------------------------------
    ws_grid = cast(Any, wb.create_sheet(title="GRID"))
    ws_grid.views.sheetView[0].showGridLines = True

    ws_grid.cell(row=1, column=1, value="DAV University").font = f_bold_12
    ws_grid.cell(row=2, column=1, value="Collection Sheet (C1) Annexure 13").font = f_bold_11
    ws_grid.cell(row=3, column=1, value=f"Examination: {exam_name} | Session: {session_str} | Date: {exam_date}").font = f_bold_10

    ws_grid.cell(row=4, column=1, value="Room Nos").font = f_bold_11

    # Header columns: Subject Code | Section | Code Wise Strength | Room 1 | Room 2 ...
    headers = ["Subject Code", "Section ", "Code Wise Strength"]
    room_list = [r_data["layout"] for r_data in rooms.values()]
    headers.extend([r.name for r in room_list])

    for col_i, h in enumerate(headers, 1):
        cell = ws_grid.cell(row=5, column=col_i, value=h)
        cell.font = f_bold_11
        cell.border = thin_border
        cell.alignment = align_center

    # Compute breakdown across all rooms
    all_subject_sections = {}
    room_counts = {r.name: {} for r in room_list}
    room_totals = {r.name: 0 for r in room_list}

    for r_info in rooms.values():
        r_name = r_info["layout"].name
        grid = r_info["grid"]
        rows_n, cols_n = grid.shape
        for r in range(rows_n):
            for c in range(cols_n):
                seat = grid[r, c]
                if seat:
                    cc = seat.get("course_code") or seat.get("subject", "GEN")
                    sc = seat.get("section", "A")
                    key = (cc, sc)
                    all_subject_sections[key] = all_subject_sections.get(key, 0) + 1
                    room_counts[r_name][key] = room_counts[r_name].get(key, 0) + 1
                    room_totals[r_name] += 1

    row_ptr = 6
    for (cc, sc), total_str in sorted(all_subject_sections.items()):
        ws_grid.cell(row=row_ptr, column=1, value=cc).font = f_bold_10
        ws_grid.cell(row=row_ptr, column=2, value=sc).font = f_reg_12
        ws_grid.cell(row=row_ptr, column=3, value=total_str).font = f_bold_10

        ws_grid.cell(row=row_ptr, column=1).border = thin_border
        ws_grid.cell(row=row_ptr, column=2).border = thin_border
        ws_grid.cell(row=row_ptr, column=3).border = thin_border

        for col_idx, r in enumerate(room_list, 4):
            cnt = room_counts[r.name].get((cc, sc), 0)
            cell = ws_grid.cell(row=row_ptr, column=col_idx, value=cnt if cnt > 0 else "")
            cell.font = f_reg_12
            cell.alignment = align_center
            cell.border = thin_border
        row_ptr += 1

    # Total row
    ws_grid.cell(row=row_ptr, column=1, value="Total").font = f_bold_11
    ws_grid.cell(row=row_ptr, column=1).border = thin_border
    ws_grid.cell(row=row_ptr, column=2, value="").border = thin_border
    total_cand_all = sum(all_subject_sections.values())
    ws_grid.cell(row=row_ptr, column=3, value=total_cand_all).font = f_bold_11
    ws_grid.cell(row=row_ptr, column=3).border = thin_border

    for col_idx, r in enumerate(room_list, 4):
        tot = room_totals[r.name]
        cell = ws_grid.cell(row=row_ptr, column=col_idx, value=tot)
        cell.font = f_bold_11
        cell.alignment = align_center
        cell.border = thin_border

    # -------------------------------------------------------------
    # SHEET 3: DATA (Candidate Master Roster)
    # -------------------------------------------------------------
    ws_data = cast(Any, wb.create_sheet(title="DATA"))
    ws_data.views.sheetView[0].showGridLines = True

    data_headers = [
        "Term Id", "Program Code", "Program Name", "Course Code", "Course Name",
        "Regd No", "Section", "Semester", "Centre", "DOE", "Session", "Timings",
        "Student Name", "Assigned Hall", "Assigned Desk"
    ]
    for col_i, h in enumerate(data_headers, 1):
        cell = ws_data.cell(row=1, column=col_i, value=h)
        cell.font = f_bold_11
        cell.border = thin_border

    d_row = 2
    for r_info in rooms.values():
        r_name = r_info["layout"].name
        grid = r_info["grid"]
        rows_n, cols_n = grid.shape
        for r in range(rows_n):
            for c in range(cols_n):
                seat = grid[r, c]
                if seat:
                    desk_code = f"Row {c+1} - Desk {r+1} (R{r+1}C{c+1})"
                    row_vals = [
                        seat.get("term_id", "125262"),
                        seat.get("program_code", ""),
                        seat.get("program_name") or seat.get("department", ""),
                        seat.get("course_code") or seat.get("subject", ""),
                        seat.get("course_name") or seat.get("subject", ""),
                        seat.get("roll_no", ""),
                        seat.get("section", "A"),
                        seat.get("semester", ""),
                        seat.get("centre", "C1"),
                        seat.get("doe", str(exam_date)),
                        seat.get("session", "M"),
                        seat.get("timings", session_str),
                        seat.get("name", ""),
                        r_name,
                        desk_code
                    ]
                    for col_i, val in enumerate(row_vals, 1):
                        cell = ws_data.cell(row=d_row, column=col_i, value=val)
                        cell.font = f_reg_12
                        cell.border = thin_border
                    d_row += 1

    out = io.BytesIO()
    wb.save(out)
    out.seek(0)
    return out.getvalue()


def export_college_format_csv(allocation_result: Dict[str, Any], exam_meta: Optional[Dict[str, str]] = None) -> bytes:
    """Export the exact room-by-room seating plan to CSV text matching the uploaded college plan."""
    meta = exam_meta or {}
    center_name = meta.get("center_name", "Academic Block - I (C-1)")
    session_str = meta.get("session_str", "Morning : 10:00 AM - 11:30 AM")
    exam_date = meta.get("exam_date", "2026-07-03")

    rooms = allocation_result.get("rooms", {})
    csv_lines = []

    for r_info in rooms.values():
        layout = r_info["layout"]
        grid = r_info["grid"]
        r_rows, r_cols = grid.shape

        # Row 1: Room No.,,,"Center & Session",,,,,,Date,,
        line1 = ["Room No.", "", "", f'"{center_name}\n{session_str}"', "", "", "", "", "", "Date", "", ""]
        csv_lines.append(",".join(line1))

        # Row 2: Room Name,,,,,,,,,Date,,
        line2 = [layout.name, "", "", "", "", "", "", "", "", str(exam_date), "", ""]
        csv_lines.append(",".join(line2))

        # Row 3: Programs
        progs = [""]
        for c in range(r_cols):
            occupied = [grid[r, c] for r in range(r_rows) if grid[r, c] is not None]
            unique_p = list(dict.fromkeys([s.get("program_name") or s.get("department", "") for s in occupied if s]))
            p_str = " / ".join(unique_p) if unique_p else ""
            progs.extend([f'"{p_str}"', ""])
        csv_lines.append(",".join(progs))

        # Row 4: Course Codes
        courses = [""]
        for c in range(r_cols):
            occupied = [grid[r, c] for r in range(r_rows) if grid[r, c] is not None]
            unique_c = list(dict.fromkeys([s.get("course_code") or s.get("subject", "") for s in occupied if s]))
            c_str = " / ".join(unique_c) if unique_c else ""
            courses.extend([f'"{c_str}"', ""])
        csv_lines.append(",".join(courses))

        # Row 5: Sections
        secs = [""]
        for c in range(r_cols):
            occupied = [grid[r, c] for r in range(r_rows) if grid[r, c] is not None]
            unique_s = list(dict.fromkeys([s.get("section", "") for s in occupied if s]))
            s_str = " / ".join(unique_s) if unique_s else ""
            secs.extend([f'"{s_str}"', ""])
        csv_lines.append(",".join(secs))

        # Row 6: Row 1, Row 2...
        row_lbls = [""]
        for c in range(r_cols):
            row_lbls.extend([f"Row {c+1}", ""])
        csv_lines.append(",".join(row_lbls))

        # Rows 7..: Desks & Student Regd Nos
        hall_total = 0
        course_sec_counts = {}
        for r in range(r_rows):
            line_r = [str(r + 1)]
            for c in range(r_cols):
                seat = grid[r, c]
                if seat:
                    hall_total += 1
                    line_r.extend([str(seat.get("roll_no", "")), ""])
                    cc = seat.get("course_code") or seat.get("subject", "GEN")
                    sc = seat.get("section", "A")
                    if cc not in course_sec_counts:
                        course_sec_counts[cc] = {}
                    course_sec_counts[cc][sc] = course_sec_counts[cc].get(sc, 0) + 1
                else:
                    line_r.extend(["", ""])
            csv_lines.append(",".join(line_r))

        # Footer 1: Course summaries
        sum_strs = []
        for cc, s_dict in course_sec_counts.items():
            tot_c = sum(s_dict.values())
            sec_parts = "; ".join([f"{sec}-{cnt}" for sec, cnt in s_dict.items()])
            sum_strs.append(f"{cc}({sec_parts}) = {tot_c}")

        if sum_strs:
            f_line = [f'"{sum_strs[0]}"', "", "", ""]
            if len(sum_strs) > 1:
                f_line.extend([f'"{sum_strs[1]}"', "", "", ""])
            csv_lines.append(",".join(f_line))

        # Footer 2: Total
        csv_lines.append(f",,,,,,,,,,,Total = {hall_total}")
        csv_lines.append("")
        csv_lines.append("")

    return "\n".join(csv_lines).encode("utf-8")
