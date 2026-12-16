"""
Generates Figure 4.1 and Figure 4.2 flowcharts for the academic report PDF.
Matches the clean, modern boxed flowchart style of the reference report.
"""

import os
import matplotlib.pyplot as plt

def generate_flowchart_4_1(output_path: str):
    fig, ax = plt.subplots(figsize=(8.5, 7.5), dpi=300)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 9)
    ax.axis('off')

    # Styles
    box_blue = dict(boxstyle="round,pad=0.6,rounding_size=0.3", fc="#e0f2fe", ec="#0284c7", lw=1.5)
    box_purple = dict(boxstyle="round,pad=0.6,rounding_size=0.3", fc="#f3e8ff", ec="#9333ea", lw=1.5)
    box_amber = dict(boxstyle="round,pad=0.6,rounding_size=0.3", fc="#fef3c7", ec="#d97706", lw=1.5)
    box_green = dict(boxstyle="round,pad=0.6,rounding_size=0.3", fc="#dcfce7", ec="#16a34a", lw=1.5)

    arrow_props = dict(arrowstyle="-|>", lw=1.5, color="#334155", mutation_scale=15)

    # Row 1 (Top)
    ax.text(1.8, 7.5, "Teacher Incharge Login\nUsername & Password Only", ha="center", va="center", bbox=box_purple, fontsize=9.0, weight="bold", color="#0f172a")
    ax.text(5.0, 7.5, "Candidate Roster Ingestion\nExcel / CSV / Multiple PDFs", ha="center", va="center", bbox=box_blue, fontsize=9.0, weight="bold", color="#0f172a")
    ax.text(8.2, 7.5, "Data Normalization &\nAbsentee Deletion Filter", ha="center", va="center", bbox=box_amber, fontsize=9.0, weight="bold", color="#0f172a")

    ax.annotate("", xy=(3.45, 7.5), xytext=(3.15, 7.5), arrowprops=arrow_props)
    ax.annotate("", xy=(6.65, 7.5), xytext=(6.45, 7.5), arrowprops=arrow_props)

    # Vertical Arrow Row 1 to Row 2
    ax.annotate("", xy=(5.0, 5.7), xytext=(5.0, 6.7), arrowprops=arrow_props)

    # Row 2 (Middle)
    ax.text(1.8, 5.0, "Examination Hall Layout\nBatch Config in One Go", ha="center", va="center", bbox=box_blue, fontsize=9.0, weight="bold", color="#0f172a")
    ax.text(5.0, 5.0, "Fisher-Yates Shuffling Core\nUnbiased O(N) Permutation", ha="center", va="center", bbox=box_blue, fontsize=9.0, weight="bold", color="#0f172a")
    ax.text(8.2, 5.0, "2D Spatial Grid Allocation\n(r + c) mod K Alternation", ha="center", va="center", bbox=box_amber, fontsize=9.0, weight="bold", color="#0f172a")

    ax.annotate("", xy=(3.45, 5.0), xytext=(3.15, 5.0), arrowprops=arrow_props)
    ax.annotate("", xy=(6.65, 5.0), xytext=(6.45, 5.0), arrowprops=arrow_props)

    # Diagonal Arrow to Row 3
    ax.annotate("", xy=(4.2, 3.2), xytext=(7.5, 4.3), arrowprops=arrow_props)

    # Row 3 (Bottom)
    ax.text(3.3, 2.5, "Live Desk Swapping Tool\nIncharge Override & Re-audit", ha="center", va="center", bbox=box_purple, fontsize=9.0, weight="bold", color="#0f172a")
    ax.text(6.8, 2.5, "Official Document Generator\nSeating PDF & Master Excel", ha="center", va="center", bbox=box_green, fontsize=9.0, weight="bold", color="#0f172a")

    ax.annotate("", xy=(5.05, 2.5), xytext=(4.85, 2.5), arrowprops=arrow_props)

    # Bottom caption note
    ax.text(5.0, 0.8, "Figure 4.1 — Examination Seating System Workflow\nProposed workflow for candidate ingestion, Fisher-Yates shuffling, and seating export", ha="center", va="center", fontsize=9.5, style="italic", color="#475569")

    fig.savefig(output_path, bbox_inches='tight', dpi=300)
    plt.close(fig)


def generate_flowchart_4_2(output_path: str):
    fig, ax = plt.subplots(figsize=(8.5, 8.5), dpi=300)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis('off')

    box_start = dict(boxstyle="round,pad=0.6,rounding_size=0.4", fc="#e0e7ff", ec="#4338ca", lw=1.5)
    box_proc = dict(boxstyle="round,pad=0.6,rounding_size=0.3", fc="#e0f2fe", ec="#0284c7", lw=1.5)
    box_amber = dict(boxstyle="round,pad=0.6,rounding_size=0.3", fc="#fef3c7", ec="#d97706", lw=1.5)
    box_red = dict(boxstyle="round,pad=0.6,rounding_size=0.3", fc="#fee2e2", ec="#ef4444", lw=1.5)
    box_green = dict(boxstyle="round,pad=0.6,rounding_size=0.3", fc="#dcfce7", ec="#16a34a", lw=1.5)

    arrow_props = dict(arrowstyle="-|>", lw=1.5, color="#334155", mutation_scale=15)

    # Flowchart levels
    ax.text(5.0, 9.2, "Start Examination Seating Allocation", ha="center", va="center", bbox=box_start, fontsize=9.5, weight="bold", color="#0f172a")
    ax.annotate("", xy=(5.0, 8.3), xytext=(5.0, 8.7), arrowprops=arrow_props)

    ax.text(5.0, 7.8, "Load Student Rosters & Group by Department", ha="center", va="center", bbox=box_proc, fontsize=9.5, weight="bold", color="#0f172a")
    ax.annotate("", xy=(5.0, 6.9), xytext=(5.0, 7.3), arrowprops=arrow_props)

    # 3-Way Branch
    ax.text(1.8, 6.2, "Department Count = 1\nSplit into Set A & Set B", ha="center", va="center", bbox=box_amber, fontsize=9.0, weight="bold", color="#0f172a")
    ax.text(5.0, 6.2, "Apply Fisher-Yates Shuffle\nWithin Each Department Pool", ha="center", va="center", bbox=box_proc, fontsize=9.0, weight="bold", color="#0f172a")
    ax.text(8.2, 6.2, "Auto-Scale Room Capacity\nEnsure Total Desks ≥ Candidates", ha="center", va="center", bbox=box_amber, fontsize=9.0, weight="bold", color="#0f172a")

    ax.annotate("", xy=(2.5, 6.6), xytext=(4.0, 7.4), arrowprops=arrow_props)
    ax.annotate("", xy=(7.5, 6.6), xytext=(6.0, 7.4), arrowprops=arrow_props)

    # Merge down to 2D allocation
    ax.annotate("", xy=(5.0, 5.0), xytext=(5.0, 5.6), arrowprops=arrow_props)
    ax.annotate("", xy=(4.5, 5.0), xytext=(2.2, 5.6), arrowprops=arrow_props)
    ax.annotate("", xy=(5.5, 5.0), xytext=(7.8, 5.6), arrowprops=arrow_props)

    ax.text(5.0, 4.5, "Execute 2D Alternating Allocation\nDept(r, c) = (r + c) mod K", ha="center", va="center", bbox=box_proc, fontsize=9.5, weight="bold", color="#0f172a")
    ax.annotate("", xy=(5.0, 3.6), xytext=(5.0, 4.0), arrowprops=arrow_props)

    # Conflict check
    ax.text(2.0, 3.0, "Clash Detected (Adjacent Same Dept)\nRun Local Stochastic Swap", ha="center", va="center", bbox=box_red, fontsize=9.0, weight="bold", color="#0f172a")
    ax.text(5.0, 3.0, "Audit Adjacency Constraints\nVerify Horizontal & Vertical Gap", ha="center", va="center", bbox=box_proc, fontsize=9.0, weight="bold", color="#0f172a")
    ax.text(8.0, 3.0, "0 Clashes Confirmed\nAccuracy = 100%", ha="center", va="center", bbox=box_green, fontsize=9.0, weight="bold", color="#0f172a")

    ax.annotate("", xy=(3.5, 3.0), xytext=(3.7, 3.0), arrowprops=arrow_props)
    ax.annotate("", xy=(6.5, 3.0), xytext=(6.3, 3.0), arrowprops=arrow_props)

    # Final Output Box
    ax.annotate("", xy=(8.0, 1.8), xytext=(8.0, 2.5), arrowprops=arrow_props)
    ax.text(8.0, 1.4, "Render Interactive Matrix &\nExport Publication PDF / Excel", ha="center", va="center", bbox=box_green, fontsize=9.0, weight="bold", color="#0f172a")

    # Bottom caption note
    ax.text(5.0, 0.4, "Figure 4.2 — Fisher-Yates and Alternating Department Seating Flow\nExecution pipeline enforcing row-column anti-cheating separation", ha="center", va="center", fontsize=9.5, style="italic", color="#475569")

    fig.savefig(output_path, bbox_inches='tight', dpi=300)
    plt.close(fig)

if __name__ == "__main__":
    out_dir = r"C:\Users\ACER\.gemini\antigravity\scratch\ai-exam-seating-system"
    generate_flowchart_4_1(os.path.join(out_dir, "figure_4_1.png"))
    generate_flowchart_4_2(os.path.join(out_dir, "figure_4_2.png"))
    print("Flowcharts generated successfully!")
