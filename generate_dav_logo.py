"""
Generates the DAV University academic seal/logo for the cover page.
"""

import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

def create_dav_logo(output_path: str):
    fig, ax = plt.subplots(figsize=(2.5, 3.2), dpi=300)
    ax.set_xlim(-1.2, 1.2)
    ax.set_ylim(-1.6, 1.6)
    ax.axis('off')

    # Shield background
    shield_path = [
        (-1.0, 1.3), (1.0, 1.3), (1.0, 0.0),
        (0.7, -0.7), (0.0, -1.3), (-0.7, -0.7), (-1.0, 0.0)
    ]
    shield = patches.Polygon(shield_path, closed=True, facecolor='#ffffff', edgecolor='#d97706', linewidth=2.5)
    ax.add_patch(shield)

    # Inner orange top section
    top_arch = patches.FancyBboxPatch((-0.85, 0.2), 1.7, 0.95, boxstyle="round,pad=0.02", facecolor='#ffedd5', edgecolor='#f97316', linewidth=1.5)
    ax.add_patch(top_arch)

    # Sunburst / Star in upper part
    angles = np.linspace(0, 2*np.pi, 16, endpoint=False)
    for a in angles:
        r1, r2 = 0.25, 0.5
        x = [0.0, r1 * np.cos(a - 0.1), r2 * np.cos(a), r1 * np.cos(a + 0.1)]
        y = [0.65, 0.65 + r1 * np.sin(a - 0.1), 0.65 + r2 * np.sin(a), 0.65 + r1 * np.sin(a + 0.1)]
        ax.fill(x, y, color='#ea580c')

    circle = patches.Circle((0, 0.65), 0.22, facecolor='#ffffff', edgecolor='#f97316', linewidth=1.5)
    ax.add_patch(circle)
    ax.text(0, 0.63, "★", fontsize=16, ha='center', va='center', color='#ea580c', weight='bold')

    # Middle green/teal waves / leaves
    wave1 = patches.Ellipse((0, 0.0), 1.4, 0.35, facecolor='#0d9488', edgecolor='#115e59', linewidth=1)
    ax.add_patch(wave1)
    wave2 = patches.Ellipse((0, -0.15), 1.1, 0.25, facecolor='#14b8a6', edgecolor='#115e59', linewidth=1)
    ax.add_patch(wave2)

    # Banner at bottom
    banner = patches.FancyBboxPatch((-0.8, -0.85), 1.6, 0.35, boxstyle="round,pad=0.02", facecolor='#ffffff', edgecolor='#d97706', linewidth=1.5)
    ax.add_patch(banner)
    ax.text(0, -0.72, "DAV UNIVERSITY", fontsize=7.5, weight='bold', ha='center', va='center', color='#0f172a', fontname='DejaVu Sans')

    fig.savefig(output_path, bbox_inches='tight', dpi=300, transparent=True)
    plt.close(fig)

if __name__ == "__main__":
    create_dav_logo(r"C:\Users\ACER\.gemini\antigravity\scratch\ai-exam-seating-system\dav_logo.png")
    print("DAV University emblem generated!")
