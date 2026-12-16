# 🎓 AI Based Examination Seating Arrangement System

An enterprise-grade, intelligent examination seating arrangement platform built with **Streamlit** and Python. The application utilizes the **Fisher-Yates (Knuth) Shuffling Algorithm** and **Simulated Annealing AI Metaheuristics** to enforce strict alternating row and column department constraints, completely eliminating adjacent same-branch candidates and preventing malpractice.

---

## 🌟 Key Features

### 1. 📐 Unbiased Fisher-Yates Shuffling Core
- Implements mathematically proven $O(N)$ Fisher-Yates random permutations.
- Eliminates modulo bias and ensures equal probability across all possible room allocations ($P(\pi) = 1/N!$).

### 2. 🧬 Spatial Grid Constraint Satisfaction (CSP)
- Seating is organized into customizable physical rooms with configurable **Rows** and **Columns**.
- **Alternating Department Rule**:
  - Horizontal neighbors: $\text{Dept}(R, C) \neq \text{Dept}(R, C \pm 1)$
  - Vertical neighbors: $\text{Dept}(R, C) \neq \text{Dept}(R \pm 1, C)$
  - Diagonal separation check option.
- If Candidate 1 belongs to Department A, Candidate 2 sitting adjacent is guaranteed to belong to Department B.

### 3. 🧠 Visible AI Model Architecture
- **Simulated Annealing AI Metaheuristic**: Iteratively minimizes energy loss $E = 100 \times \text{clashes}$, with real-time Plotly convergence loss plots.
- **Fisher-Yates CSP Interleaver**: Deterministic constraint propagation with snake/checkerboard grid filling.
- **Graph-Coloring (Welsh-Powell) AI**: Treats desks as vertices and adjacent physical proximity as conflict edges.
- Real-time metrics: Zero-Clash Accuracy (100%), Mean Manhattan Anti-Cheating Distance, Department Spatial Entropy, Capacity Utilization.

### 4. 📁 Multi-File Upload & Ingestion (Excel & PDF)
- Upload multiple **Excel (.xlsx, .xls)**, **CSV**, or **PDF** candidate lists at once (e.g. CSE batch + EEE batch + MECH batch).
- Automatic smart column normalization (`Roll No`, `Candidate Name`, `Department`, `Subject`, `Semester`).

### 5. 🗑️ Student Deletion via PDF / Excel & Live CRUD
- Upload an **Absentee or Disqualification PDF/Excel** to instantly de-register matching students with a visual diff report.
- Full manual CRUD: Add new students, edit details, or remove individual candidates.

### 6. 🔀 Flexible Reshuffling & Interactive Manual Overrides
- Reshuffle at any time with custom random seeds or click **🎲 Reshuffle** for instant re-generation.
- **⚡ Batch Class Resize (In One Go)**: Change the Rows and Columns for every examination hall simultaneously in one click.
- **🔒 Privacy-Compliant Shuffling Cards**: Visual desk cards display strictly the student's **Registration / Roll Number** (no names on desks).
- **🎓 1-Click Candidate Inspector**: Click any Registration Number on the grid to pop open a detailed modal dialog and profile inspector showing full Student Name, Department/Program, Course Code & Name, Class Section, Semester, Hall, and Desk location.
- Interactive seat swapper: Select any two desk coordinates to manually swap candidates with instant live conflict re-auditing.

### 7. 📄 Official Document Export (Exact College Format)
- **🏛️ University Seating Plan (.xlsx)**: Exact replica of the university seating plan featuring:
  - **`SEATING_PLAN` Sheet**: Formatted by aisle columns (`Row 1`..`Row 6`) with Room Number, Academic Block, Session Timings, Date, Program Name, Course Code, Section, student registration numbers, course breakdown count, and room totals.
  - **`GRID` Sheet**: Collection Sheet summary matrix showing Subject Code, Section, Code-Wise Strength, and room-wise distribution.
  - **`DATA` Sheet**: Candidate Master Roster with assigned rooms and desks.
- **📥 University Seating Plan (.csv)**: Clean comma-separated export of the exact seating plan.
- **Printable Seating Plan PDF**: Landscape document featuring official header, 2D visual room grid, candidate roster, and invigilator signature lines.
- **Complete 26-Page Academic Project Report (PDF)**: Formal academic project documentation.

---

## 🚀 Quick Start

### 1. Requirements
Ensure Python 3.10+ is installed with the following packages:
```bash
pip install streamlit pandas numpy openpyxl reportlab pypdf scikit-learn plotly
```

### 2. Launch the Application
Run the Streamlit application:
```bash
streamlit run app.py
```
Or use the provided launcher:
```cmd
run_app.bat
```

The application will open in your browser at `http://localhost:8501`.

---

## 📂 Project Structure

```
ai-exam-seating-system/
│
├── app.py                 # Main Streamlit web application & UI
├── ai_engine.py           # Fisher-Yates, CSP Interleaver, & Simulated Annealing AI
├── parser.py              # Multi-file Excel/CSV/PDF parser & Deletion handler
├── exporter.py            # Publication-grade PDF and Excel generator
├── sample_data.py         # Mock data generator for rapid testing
├── styles.py              # Custom modern CSS styles
├── test_system.py         # Integration test suite
├── run_app.bat            # Windows one-click batch launcher
├── sample_files/          # Pre-generated Excel and PDF test files
│   ├── sample_cse_students.xlsx
│   ├── sample_eee_students.xlsx
│   ├── sample_mech_students.pdf
│   └── sample_absentee_deletion.pdf
└── README.md              # Project documentation
```
