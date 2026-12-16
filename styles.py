"""
Custom CSS styles for AI-based Examination Seating Arrangement System.
Features a modern, dynamic, high-contrast academic UI with sleek cards, badges, and desk grid layouts.
"""

CUSTOM_CSS = """
<style>
/* Main typography and container styling */
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;600&display=swap');

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
}

/* Header Banner */
.hero-header {
    background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 50%, #312e81 100%);
    border-radius: 18px;
    padding: 2.2rem 2.5rem;
    margin-bottom: 2rem;
    box-shadow: 0 20px 35px -10px rgba(15, 23, 42, 0.45);
    border: 1px solid rgba(255, 255, 255, 0.12);
    position: relative;
    overflow: hidden;
}

.hero-header::before {
    content: "";
    position: absolute;
    top: -50%;
    right: -10%;
    width: 320px;
    height: 320px;
    background: radial-gradient(circle, rgba(14, 165, 233, 0.25) 0%, rgba(99, 102, 241, 0.05) 70%, transparent 100%);
    border-radius: 50%;
    pointer-events: none;
}

.hero-title {
    font-size: 2.4rem;
    font-weight: 800;
    color: #ffffff;
    letter-spacing: -0.03em;
    margin: 0;
    line-height: 1.15;
    background: linear-gradient(90deg, #ffffff 0%, #cbd5e1 50%, #38bdf8 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.hero-subtitle {
    font-size: 1.05rem;
    color: #94a3b8;
    margin-top: 0.6rem;
    font-weight: 400;
}

.hero-badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: rgba(14, 165, 233, 0.15);
    border: 1px solid rgba(56, 189, 248, 0.4);
    color: #38bdf8;
    padding: 4px 12px;
    border-radius: 9999px;
    font-size: 0.8rem;
    font-weight: 600;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    margin-bottom: 0.8rem;
}

/* Metric Cards */
.metric-container {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 14px;
    padding: 1.2rem 1.4rem;
    box-shadow: 0 4px 12px -2px rgba(0, 0, 0, 0.05);
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.metric-container:hover {
    transform: translateY(-2px);
    box-shadow: 0 10px 20px -3px rgba(0, 0, 0, 0.08);
}

.metric-title {
    font-size: 0.82rem;
    font-weight: 600;
    color: #64748b;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}

.metric-value {
    font-size: 1.85rem;
    font-weight: 800;
    color: #0f172a;
    margin-top: 0.25rem;
}

.metric-footer {
    font-size: 0.78rem;
    color: #10b981;
    font-weight: 600;
    margin-top: 0.3rem;
}

/* Desk Card Styling */
.seat-card {
    border-radius: 12px;
    padding: 12px 10px;
    margin: 4px;
    background: #ffffff;
    border: 2px solid #e2e8f0;
    text-align: center;
    box-shadow: 0 2px 6px rgba(0,0,0,0.04);
    transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
    min-height: 110px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}

.seat-card:hover {
    transform: translateY(-3px) scale(1.02);
    box-shadow: 0 8px 16px rgba(0, 0, 0, 0.1);
}

.seat-code {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.75rem;
    font-weight: 700;
    color: #64748b;
    border-bottom: 1px dashed #cbd5e1;
    padding-bottom: 4px;
    margin-bottom: 4px;
}

.seat-roll {
    font-family: 'JetBrains Mono', monospace;
    font-weight: 700;
    font-size: 0.88rem;
    color: #0f172a;
}

.seat-name {
    font-size: 0.78rem;
    font-weight: 600;
    color: #334155;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    margin: 2px 0;
}

.seat-dept {
    font-size: 0.72rem;
    font-weight: 700;
    padding: 2px 6px;
    border-radius: 6px;
    display: inline-block;
    text-transform: uppercase;
}

.seat-empty {
    border: 2px dashed #cbd5e1;
    background: #f8fafc;
    color: #94a3b8;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 0.82rem;
    font-weight: 600;
}

/* Department Color Variations */
.dept-cs {
    background: #e0f2fe !important;
    border-color: #0284c7 !important;
    color: #0369a1 !important;
}
.dept-badge-cs {
    background: #0284c7;
    color: #ffffff;
}

.dept-ee {
    background: #fef3c7 !important;
    border-color: #d97706 !important;
    color: #b45309 !important;
}
.dept-badge-ee {
    background: #d97706;
    color: #ffffff;
}

.dept-me {
    background: #dcfce7 !important;
    border-color: #16a34a !important;
    color: #15803d !important;
}
.dept-badge-me {
    background: #16a34a;
    color: #ffffff;
}

.dept-ce {
    background: #f3e8ff !important;
    border-color: #9333ea !important;
    color: #7e22ce !important;
}
.dept-badge-ce {
    background: #9333ea;
    color: #ffffff;
}

.dept-generic {
    background: #ffe4e6 !important;
    border-color: #e11d48 !important;
    color: #be123c !important;
}
.dept-badge-generic {
    background: #e11d48;
    color: #ffffff;
}

/* Conflict state */
.seat-conflict {
    border: 3px solid #ef4444 !important;
    background: #fee2e2 !important;
    animation: pulse 1.8s infinite;
}

@keyframes pulse {
    0% { box-shadow: 0 0 0 0 rgba(239, 68, 68, 0.6); }
    70% { box-shadow: 0 0 0 8px rgba(239, 68, 68, 0); }
    100% { box-shadow: 0 0 0 0 rgba(239, 68, 68, 0); }
}

/* Blackboard/Room podium indicator */
.room-podium {
    background: linear-gradient(90deg, #1e293b, #334155, #1e293b);
    color: #f8fafc;
    text-align: center;
    padding: 8px 16px;
    border-radius: 8px;
    font-weight: 700;
    font-size: 0.85rem;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    margin-bottom: 1.5rem;
    border: 1px solid #475569;
    box-shadow: inset 0 2px 4px rgba(0,0,0,0.3);
}

/* AI Model Card */
.ai-card {
    background: linear-gradient(145deg, #ffffff, #f8fafc);
    border: 1px solid #e2e8f0;
    border-radius: 14px;
    padding: 1.4rem;
    box-shadow: 0 4px 14px rgba(0,0,0,0.03);
}

.ai-pill {
    background: #e0e7ff;
    color: #4338ca;
    padding: 3px 10px;
    border-radius: 20px;
    font-size: 0.75rem;
    font-weight: 700;
}

/* Clean buttons styling override */
div.stButton > button:first-child {
    border-radius: 10px;
    font-weight: 600;
    transition: all 0.2s ease;
}

/* Tabs styling */
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 8px 8px 0px 0px;
    padding: 8px 16px;
    font-weight: 600;
}
</style>
"""
