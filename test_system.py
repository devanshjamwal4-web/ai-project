"""
Integration test suite for Examination Seating Arrangement System.
Validates parser, Fisher-Yates alternating department arrangement, deletion, and exporters.
"""

import os
import sys
from typing import Any, cast

# Ensure standard output uses UTF-8
if sys.platform.startswith("win"):
    cast(Any, sys.stdout).reconfigure(encoding="utf-8")

sys.path.insert(0, os.path.dirname(__file__))

from parser import process_deletion_file, parse_pdf, parse_excel_or_csv
from ai_engine import RoomLayout, SeatingArranger, compute_seating_metrics, fisher_yates_shuffle
from exporter import export_seating_to_excel, export_seating_to_pdf
from sample_data import get_default_students_dataframe


def test_fisher_yates():
    print("Testing Fisher-Yates Shuffle...")
    items = list(range(50))
    shuffled = fisher_yates_shuffle(items)
    assert len(shuffled) == 50
    assert set(shuffled) == set(items)
    print("✅ Fisher-Yates shuffle verified.")


def test_alternating_seating_arrangement():
    print("Testing Row & Column Alternating Seating Arrangement...")
    df = get_default_students_dataframe()
    rooms = [
        RoomLayout("r1", "Hall A", rows=4, cols=4),
        RoomLayout("r2", "Hall B", rows=4, cols=4)
    ]

    arranger = SeatingArranger(df, rooms, seed=42)
    result = arranger.arrange()
    assert "rooms" in result
    assert result["total_clashes"] == 0, f"Clashes were {result['total_clashes']}"
    metrics = compute_seating_metrics(result, len(df))
    assert metrics["accuracy"] == 100.0
    assert metrics["assigned_seats"] == 32
    print("✅ Fisher-Yates alternating seating passed with 0 clashes and 100% accuracy.")


def test_file_parsers_and_pdf_shuffling():
    print("Testing File Parsers & PDF Ingestion...")
    sample_dir = os.path.join(os.path.dirname(__file__), "sample_files")
    
    # Test Excel
    cs_path = os.path.join(sample_dir, "sample_cse_students.xlsx")
    with open(cs_path, "rb") as f:
        df_cs = parse_excel_or_csv(f.read(), "sample_cse_students.xlsx")
    assert len(df_cs) == 8
    assert "CSE" in df_cs["department"].values

    # Test PDF
    me_path = os.path.join(sample_dir, "sample_mech_students.pdf")
    with open(me_path, "rb") as f:
        df_me = parse_pdf(f.read(), "sample_mech_students.pdf")
    assert len(df_me) >= 8

    # Test Seating with newly parsed PDF students
    rooms = [RoomLayout("r1", "Hall A", rows=4, cols=4)]
    arranger = SeatingArranger(df_me, rooms, seed=123)
    res_me = arranger.arrange()
    assert res_me["total_clashes"] == 0
    print("✅ PDF parsing and automatic shuffling verified.")

    # Test Deletion
    del_path = os.path.join(sample_dir, "sample_absentee_deletion.pdf")
    with open(del_path, "rb") as f:
        up_df, del_df, _msg = process_deletion_file(f.read(), "sample_absentee_deletion.pdf", get_default_students_dataframe())
    assert isinstance(_msg, str)
    assert len(del_df) > 0
    assert len(up_df) == len(get_default_students_dataframe()) - len(del_df)
    print(f"✅ Parser & Deletion passed ({len(del_df)} removed).")


def test_exporters():
    print("Testing Exporters...")
    df = get_default_students_dataframe()
    rooms = [RoomLayout("r1", "Hall A", rows=4, cols=4), RoomLayout("r2", "Hall B", rows=4, cols=4)]
    arranger = SeatingArranger(df, rooms, seed=42)
    result = arranger.arrange()

    pdf_bytes = export_seating_to_pdf(result, "Final Exam")
    assert len(pdf_bytes) > 1000
    assert pdf_bytes.startswith(b"%PDF")

    excel_bytes = export_seating_to_excel(result)
    assert len(excel_bytes) > 1000
    print("✅ PDF & Excel exporters passed.")


def test_college_format_exporter():
    print("Testing College Format Exporter (Uploaded University Layout)...")
    from sample_data import get_dav_college_roster_df, get_dav_college_rooms
    from exporter import export_college_format_excel, export_college_format_csv

    df = get_dav_college_roster_df()
    rooms = get_dav_college_rooms()
    assert len(df) == 554, f"Expected 554 students, got {len(df)}"
    assert len(rooms) == 12, f"Expected 12 rooms, got {len(rooms)}"

    arranger = SeatingArranger(df, rooms, seed=42)
    result = arranger.arrange()
    assert result["total_clashes"] == 0, f"Expected 0 clashes, got {result['total_clashes']}"

    # Verify Excel workbook with SEATING_PLAN, GRID, and DATA sheets
    excel_bytes = export_college_format_excel(result)
    assert len(excel_bytes) > 10000, "College format Excel output too small"

    import openpyxl, io
    wb = openpyxl.load_workbook(io.BytesIO(excel_bytes))
    assert "SEATING_PLAN" in wb.sheetnames, "SEATING_PLAN sheet missing"
    assert "GRID" in wb.sheetnames, "GRID sheet missing"
    assert "DATA" in wb.sheetnames, "DATA sheet missing"

    # Verify CSV export
    csv_bytes = export_college_format_csv(result)
    assert len(csv_bytes) > 5000, "College format CSV output too small"
    csv_text = csv_bytes.decode("utf-8")
    assert "Academic Block - I (C-1)" in csv_text
    assert "Room No." in csv_text
    print("✅ College format Excel (SEATING_PLAN, GRID, DATA) and CSV exporters passed.")


def test_admin_authentication():
    print("Testing Teacher Incharge Admin Authentication...")
    import secrets
    from auth import verify_admin_credentials

    test_pass = secrets.token_urlsafe(16)
    saved = {k: os.environ.get(k) for k in ("SEATING_ADMIN_USER", "SEATING_ADMIN_PASS")}
    os.environ["SEATING_ADMIN_USER"] = "incharge"
    os.environ["SEATING_ADMIN_PASS"] = test_pass
    try:
        assert verify_admin_credentials("incharge", test_pass) is True
        assert verify_admin_credentials("INCHARGE", test_pass) is True
        assert verify_admin_credentials("student", test_pass) is False
        assert verify_admin_credentials("incharge", "wrongpass") is False
        assert verify_admin_credentials("", "") is False
    finally:
        for key, value in saved.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value
    print("✅ Teacher Incharge Authentication verification passed.")


if __name__ == "__main__":
    test_fisher_yates()
    test_alternating_seating_arrangement()
    test_file_parsers_and_pdf_shuffling()
    test_exporters()
    test_college_format_exporter()
    test_admin_authentication()
    print("\n🎉 ALL TESTS PASSED SUCCESSFULLY!")
