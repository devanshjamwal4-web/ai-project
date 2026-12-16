"""
Robust document parser module for Examination Seating Arrangement System.
Handles multi-format uploads (Excel, CSV, PDF), smart column mapping,
multi-file merging, department auto-inference, and PDF/Excel student deletion lists.
"""

import io
import re
from typing import List, Optional, Tuple
import pandas as pd
from pypdf import PdfReader


COLUMN_SYNONYMS = {
    "roll_no": [
        "regd_no", "regdno", "reg_no", "regno", "registration_no", "registration", 
        "roll_no", "rollno", "roll", "student_id", "enrollment", "enrollment_no", 
        "seat_no", "hall_ticket", "usn", "candidate_id"
    ],
    "name": [
        "student_name", "candidate_name", "full_name", "name", 
        "student", "applicant_name", "candidate"
    ],
    "department": [
        "dept", "department", "branch", "stream", 
        "discipline", "dept_name", "major"
    ],
    "program_code": [
        "program_code", "prog_code", "program_id"
    ],
    "program_name": [
        "program_name", "program_title", "program", "degree", "course_program"
    ],
    "course_code": [
        "course_code", "coursecode", "subject_code", "sub_code", "paper_code"
    ],
    "course_name": [
        "course_name", "coursename", "subject_name", "paper_name", "paper_title", "course_title"
    ],
    "section": [
        "section", "sec", "sec_name", "batch"
    ],
    "subject": [
        "subject", "paper", "exam_paper", "course"
    ],
    "semester": [
        "sem", "semester", "year", "term", "academic_year"
    ],
    "doe": [
        "doe", "exam_date", "date_of_exam", "date"
    ],
    "session": [
        "session", "shift", "slot"
    ],
    "timings": [
        "timings", "timing", "time", "exam_time"
    ],
    "centre": [
        "centre", "center", "centre_name"
    ]
}

# Common department abbreviations
DEPT_PATTERNS = {
    r'\b(CSE|CS|COMP|COMPUTER)\b': "CSE",
    r'\b(ECE|EC|ELECTRONICS)\b': "ECE",
    r'\b(EEE|EE|ELECTRICAL)\b': "EEE",
    r'\b(MECH|ME|MECHANICAL)\b': "MECH",
    r'\b(CIVIL|CE)\b': "CIVIL",
    r'\b(IT|INFO|INFORMATION)\b': "IT",
    r'\b(AI|AIML|DS|DATA)\b': "AI&DS",
    r'\b(BIO|BIOTECH|BT)\b': "BIOTECH",
    r'\b(MBA|BBA|MGMT)\b': "MGMT",
    r'\b(BCA|MCA)\b': "MCA",
    r'\b(CHEM|CHEMICAL)\b': "CHEM"
}


def normalize_col_name(col: str) -> str:
    """Normalize column header to snake_case alphanumeric."""
    col_str = str(col).strip().lower()
    col_str = re.sub(r'[\s\-_./]+', '_', col_str)
    col_str = re.sub(r'[^a-z0-9_]', '', col_str)
    return col_str


def infer_department_from_string(text: str) -> Optional[str]:
    """Check text (e.g. filename, roll no, header) for known department acronyms."""
    if not text:
        return None
    upper_text = text.upper()
    for pattern, dept_name in DEPT_PATTERNS.items():
        if re.search(pattern, upper_text):
            return dept_name
    return None


def map_columns(df: pd.DataFrame, default_dept: Optional[str] = None) -> pd.DataFrame:
    """Automatically detect and standardize column names based on synonyms."""
    mapped_df = df.copy()
    raw_cols = list(mapped_df.columns)
    normalized = [normalize_col_name(c) for c in raw_cols]

    rename_map = {}
    used_targets = set()

    for std_key, synonyms in COLUMN_SYNONYMS.items():
        if std_key in used_targets:
            continue
        for idx, norm_col in enumerate(normalized):
            if norm_col in synonyms and raw_cols[idx] not in rename_map:
                rename_map[raw_cols[idx]] = std_key
                used_targets.add(std_key)
                break

    mapped_df = mapped_df.rename(columns=rename_map)

    # Ensure required columns exist, fill sensible defaults if missing
    if "roll_no" not in mapped_df.columns:
        if len(mapped_df.columns) > 0:
            first_col = mapped_df.columns[0]
            mapped_df["roll_no"] = mapped_df[first_col].astype(str)
        else:
            mapped_df["roll_no"] = [f"STU{i+1:04d}" for i in range(len(mapped_df))]

    if "name" not in mapped_df.columns:
        if len(mapped_df.columns) > 1 and mapped_df.columns[1] != "roll_no":
            mapped_df["name"] = mapped_df[mapped_df.columns[1]].astype(str)
        else:
            mapped_df["name"] = [f"Student {r}" for r in mapped_df["roll_no"]]

    if "department" not in mapped_df.columns:
        # Check if program_name is present
        if "program_name" in mapped_df.columns:
            mapped_df["department"] = mapped_df["program_name"].astype(str)
        else:
            # Try inferring from roll number prefix if possible
            inferred = []
            for r in mapped_df["roll_no"]:
                d = infer_department_from_string(str(r))
                inferred.append(d if d else (default_dept or "GENERAL"))
            mapped_df["department"] = inferred
    else:
        # If department column has empty or generic values, replace with default_dept
        if default_dept:
            mapped_df["department"] = mapped_df["department"].fillna(default_dept)

    # If course_code is present and subject is missing or generic, map it
    if "course_code" in mapped_df.columns and "subject" not in mapped_df.columns:
        if "course_name" in mapped_df.columns:
            mapped_df["subject"] = mapped_df["course_code"].astype(str) + " - " + mapped_df["course_name"].astype(str)
        else:
            mapped_df["subject"] = mapped_df["course_code"].astype(str)
    elif "subject" not in mapped_df.columns:
        mapped_df["subject"] = "Final Exam"

    if "semester" not in mapped_df.columns:
        mapped_df["semester"] = "Sem-VI"

    # Clean text data
    mapped_df["roll_no"] = mapped_df["roll_no"].astype(str).str.strip()
    mapped_df["name"] = mapped_df["name"].astype(str).str.strip()
    mapped_df["department"] = mapped_df["department"].astype(str).str.strip().str.upper()
    mapped_df["subject"] = mapped_df["subject"].astype(str).str.strip()
    mapped_df["semester"] = mapped_df["semester"].astype(str).str.strip()

    # Drop empty roll numbers and headers that got treated as rows
    mapped_df = mapped_df[mapped_df["roll_no"].str.len() > 0]
    mapped_df = mapped_df[~mapped_df["roll_no"].str.lower().isin(["roll", "roll_no", "roll no", "s.no", "sl no", "sno", "regd no", "regd_no"])]

    # Collect and ensure all rich examination columns are preserved
    cols_to_keep = ["roll_no", "name", "department", "subject", "semester"]
    extras = ["program_name", "course_code", "course_name", "section", "doe", "session", "timings", "centre"]
    for extra in extras:
        if extra in mapped_df.columns:
            mapped_df[extra] = mapped_df[extra].astype(str).str.strip()
            cols_to_keep.append(extra)
        else:
            if extra == "program_name":
                mapped_df[extra] = mapped_df["department"]
            elif extra == "course_code":
                mapped_df[extra] = mapped_df["subject"]
            elif extra == "course_name":
                mapped_df[extra] = mapped_df["subject"]
            elif extra == "section":
                mapped_df[extra] = "A"
            else:
                mapped_df[extra] = ""
            cols_to_keep.append(extra)

    return mapped_df[cols_to_keep].reset_index(drop=True)


def parse_excel_or_csv(file_bytes: bytes, filename: str) -> pd.DataFrame:
    """Parse Excel (.xlsx, .xls) or CSV file into a DataFrame."""
    lower_name = filename.lower()
    bio = io.BytesIO(file_bytes)

    if lower_name.endswith(".csv"):
        try:
            df = pd.read_csv(bio)
        except Exception:
            bio.seek(0)
            df = pd.read_csv(bio, encoding="latin1")
    else:
        try:
            xl = pd.ExcelFile(bio)
            target_sheet = 0
            for s in xl.sheet_names:
                if isinstance(s, str) and s.strip().lower() in ["data", "students", "roster", "candidates", "master"]:
                    target_sheet = s
                    break
            df = pd.read_excel(xl, sheet_name=target_sheet)
        except Exception:
            bio.seek(0)
            df = pd.read_excel(bio)

    default_dept = infer_department_from_string(filename)
    return map_columns(df, default_dept=default_dept)


def parse_pdf(file_bytes: bytes, filename: str) -> pd.DataFrame:
    """
    Ultra-resilient PDF extractor for examination rosters.
    Extracts student records from:
    1. Header-driven column-stride tables (e.g. ReportLab, Word, Adobe tables)
    2. Delimited rows (pipe, tab, comma, multi-space)
    3. Numbered lists (1. Roll Name Dept)
    4. Free-form token stream with semantic role matching
    """
    bio = io.BytesIO(file_bytes)
    reader = PdfReader(bio)
    full_text = []

    for page in reader.pages:
        text = page.extract_text()
        if text:
            full_text.append(text)

    joined_text = "\n".join(full_text)
    lines = [line.strip() for line in joined_text.splitlines() if line.strip()]

    # Infer department from filename or document header text
    doc_header_dept = infer_department_from_string(filename)
    if not doc_header_dept:
        for l in lines[:8]:
            found_dept = infer_department_from_string(l)
            if found_dept:
                doc_header_dept = found_dept
                break

    records = []

    # Strategy 1: Header-driven sequential cell stride (e.g. ReportLab or Adobe table cells)
    # Detect where header cells occur consecutively
    known_headers = ["roll no", "roll_no", "roll", "student name", "name", "candidate name", "department", "dept", "branch", "subject", "semester", "sem"]
    header_indices = []
    for idx, l in enumerate(lines[:25]):
        clean_l = l.lower().strip()
        if any(clean_l == h or clean_l.startswith(h) for h in known_headers):
            header_indices.append(idx)

    # Check if we have consecutive header lines (e.g. indices 2, 3, 4, 5, 6)
    if len(header_indices) >= 3 and (header_indices[-1] - header_indices[0] == len(header_indices) - 1):
        num_cols = len(header_indices)
        header_names = [lines[i].lower() for i in header_indices]
        start_data_idx = header_indices[-1] + 1

        # Read in strides of num_cols
        curr_idx = start_data_idx
        while curr_idx + num_cols <= len(lines):
            chunk = lines[curr_idx : curr_idx + num_cols]
            # Verify chunk doesn't look like footer / page number
            if not any("page" in c.lower() for c in chunk):
                row_dict = {}
                for h_name, cell_val in zip(header_names, chunk):
                    if "roll" in h_name:
                        row_dict["roll_no"] = cell_val
                    elif "name" in h_name:
                        row_dict["name"] = cell_val
                    elif "dept" in h_name or "branch" in h_name:
                        row_dict["department"] = cell_val
                    elif "subj" in h_name or "paper" in h_name:
                        row_dict["subject"] = cell_val
                    elif "sem" in h_name:
                        row_dict["semester"] = cell_val

                if "roll_no" in row_dict:
                    records.append(row_dict)
            curr_idx += num_cols

    # Strategy 2: Delimited lines (|, \t, ,, or 2+ spaces)
    if len(records) < 3:
        for line in lines:
            lower_l = line.lower()
            if any(w in lower_l for w in ["examination", "attendance sheet", "candidate list", "seating plan"]):
                continue
            if "roll" in lower_l and ("name" in lower_l or "dept" in lower_l):
                continue

            parts = []
            if "|" in line:
                parts = [p.strip() for p in line.split("|") if p.strip()]
            elif "\t" in line:
                parts = [p.strip() for p in line.split("\t") if p.strip()]
            elif "," in line:
                parts = [p.strip() for p in line.split(",") if p.strip()]
            else:
                parts = [p.strip() for p in re.split(r'\s{2,}', line) if p.strip()]

            if len(parts) >= 2 and len(parts[0]) > 0:
                if parts[0].isdigit() and len(parts) >= 3 and len(parts[0]) <= 3:
                    roll = parts[1]
                    name = parts[2] if len(parts) > 2 else f"Student_{roll}"
                    dept = parts[3] if len(parts) > 3 else (doc_header_dept or "GENERAL")
                else:
                    roll = parts[0]
                    name = parts[1] if len(parts) > 1 else f"Student_{roll}"
                    dept = parts[2] if len(parts) > 2 else (doc_header_dept or "GENERAL")

                if not roll.lower().startswith("page"):
                    records.append({
                        "roll_no": roll,
                        "name": name,
                        "department": dept,
                        "subject": parts[3] if len(parts) > 3 else "Final Exam",
                        "semester": parts[4] if len(parts) > 4 else "Sem-VI"
                    })

    # Strategy 3: Numbered line fallback (e.g. "1. 22CS01 Alice Smith CSE")
    if len(records) < 3:
        for line in lines:
            m = re.match(r'^(?:\d+[\.\)]\s*)?([A-Za-z0-9\-_]{3,15})\s+([A-Za-z\s]{3,30})(?:\s+([A-Za-z]{2,10}))?', line)
            if m:
                records.append({
                    "roll_no": m.group(1).strip(),
                    "name": m.group(2).strip(),
                    "department": m.group(3).strip() if m.group(3) else (doc_header_dept or "GENERAL"),
                    "subject": "Final Exam",
                    "semester": "Sem-VI"
                })

    if not records:
        raise ValueError(f"Could not extract student records from '{filename}'. Please ensure the PDF contains readable text or tables.")

    df = pd.DataFrame(records)
    return map_columns(df, default_dept=doc_header_dept)


def parse_uploaded_files(uploaded_files: list) -> Tuple[pd.DataFrame, List[str]]:
    """
    Parse multiple uploaded files (PDFs, Excel, CSV) and aggregate into a unified DataFrame.
    Automatically assigns departments from filenames if unassigned.
    """
    aggregated_records = []
    logs = []

    for file in uploaded_files:
        name = file.name
        content = file.getvalue()
        try:
            if name.lower().endswith(".pdf"):
                df = parse_pdf(content, name)
            elif name.lower().endswith((".xlsx", ".xls", ".csv")):
                df = parse_excel_or_csv(content, name)
            else:
                logs.append(f"⚠️ Skipped unsupported file: {name}")
                continue

            df["source_file"] = name
            aggregated_records.append(df)
            logs.append(f"✅ Loaded {len(df)} candidate(s) from '{name}'")
        except Exception as e:
            logs.append(f"❌ Failed to parse '{name}': {str(e)}")

    if not aggregated_records:
        return pd.DataFrame(columns=["roll_no", "name", "department", "subject", "semester", "source_file"]), logs

    master_df = pd.concat(aggregated_records, ignore_index=True)
    # Deduplicate by roll_no, keeping first occurrence
    initial_count = len(master_df)
    master_df = master_df.drop_duplicates(subset=["roll_no"], keep="first").reset_index(drop=True)
    dedup_removed = initial_count - len(master_df)
    if dedup_removed > 0:
        logs.append(f"ℹ️ Removed {dedup_removed} duplicate candidate(s).")

    # If all candidates end up in single department (e.g. single PDF uploaded),
    # check if we can differentiate departments via roll numbers or sub-branches
    unique_depts = master_df["department"].unique()
    if len(unique_depts) == 1 and unique_depts[0] == "GENERAL":
        # Check if roll numbers have prefixes (e.g. CS..., ME..., EE...)
        inferred_depts = [infer_department_from_string(r) for r in master_df["roll_no"]]
        valid_inferred = [d for d in inferred_depts if d is not None]
        if len(set(valid_inferred)) > 1:
            master_df["department"] = [d if d else "GENERAL" for d in inferred_depts]
            logs.append("ℹ️ Inferred multiple departments from candidate roll numbers.")

    return master_df, logs


def process_deletion_file(file_bytes: bytes, filename: str, current_df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame, str]:
    """
    Parse a deletion/absentee file (PDF or Excel) and remove matching students from current_df.
    Returns (updated_df, deleted_df, message).
    """
    if current_df is None or len(current_df) == 0:
        return pd.DataFrame(), pd.DataFrame(), "Current candidate database is empty."

    name = filename.lower()
    deletion_rolls = set()

    if name.endswith(".pdf"):
        bio = io.BytesIO(file_bytes)
        reader = PdfReader(bio)
        text = "\n".join([page.extract_text() or "" for page in reader.pages])
        existing_rolls = set(current_df["roll_no"].str.upper())
        tokens = re.findall(r'[A-Za-z0-9\-_]+', text)
        for t in tokens:
            if t.upper() in existing_rolls:
                deletion_rolls.add(t.upper())
    else:
        del_df = parse_excel_or_csv(file_bytes, filename)
        if "roll_no" in del_df.columns:
            deletion_rolls = set(del_df["roll_no"].astype(str).str.strip().str.upper())

    if not deletion_rolls:
        return current_df, pd.DataFrame(), f"No matching student roll numbers found in '{filename}'."

    mask = current_df["roll_no"].astype(str).str.upper().isin(deletion_rolls)
    deleted_df = current_df[mask].copy()
    updated_df = current_df[~mask].copy().reset_index(drop=True)

    msg = f"Successfully removed {len(deleted_df)} student(s) identified in '{filename}'."
    return updated_df, deleted_df, msg
