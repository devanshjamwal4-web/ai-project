import pypdf

pdf_path = r"C:\Users\ACER\.gemini\antigravity\scratch\ai-exam-seating-system\AI_Based_Examination_Seating_Arrangement_System_Report.pdf"
reader = pypdf.PdfReader(pdf_path)
print("Total pages:", len(reader.pages))
for i, page in enumerate(reader.pages):
    txt = page.extract_text() or ""
    lines = [l.strip() for l in txt.splitlines() if l.strip()]
    first_l = lines[0] if lines else "<empty>"
    last_l = lines[-1] if lines else "<empty>"
    print(f"Page {i+1:2d}: Top='{first_l[:35]}' ... Bottom='{last_l[:40]}'")
