"""
AI Based Examination Seating Arrangement System.
Streamlit Application.
Features:
- Pure Fisher-Yates (Knuth) Shuffling Engine
- Row and Column Spatial Alternating Department Constraints (adjacent seats differ)
- Automatic PDF & Excel ingestion with auto-scaling room capacity
- Student deletion via PDF / Excel upload or manual CRUD
- Interactive seat swapping and official PDF/Excel report exports
"""

import datetime
import importlib
import math
import os
import random
import pandas as pd
import plotly.express as px
import streamlit as st

from styles import CUSTOM_CSS
from auth import admin_login_configured, verify_admin_credentials
from parser import parse_uploaded_files, process_deletion_file

# Safe dynamic import with reload to prevent stale cached module errors in Streamlit
try:
    import ai_engine
    importlib.reload(ai_engine)
    from ai_engine import RoomLayout, SeatingArranger, compute_seating_metrics, auto_scale_rooms, generate_adaptive_rooms
except (ImportError, AttributeError):
    import ai_engine
    RoomLayout = getattr(ai_engine, "RoomLayout")
    SeatingArranger = getattr(ai_engine, "SeatingArranger", getattr(ai_engine, "AISeatingOptimizer"))
    compute_seating_metrics = getattr(ai_engine, "compute_seating_metrics")
    auto_scale_rooms = getattr(ai_engine, "auto_scale_rooms")
    if hasattr(ai_engine, "generate_adaptive_rooms"):
        generate_adaptive_rooms = getattr(ai_engine, "generate_adaptive_rooms")
    else:
        def generate_adaptive_rooms(total_students, seed=None):
            rng = random.Random(seed) if seed is not None else random.Random()
            if total_students <= 0:
                return [RoomLayout("hall_ac_101", "Examination Hall AC-101", 5, 6, bench_capacity=1)]
            if total_students <= 42:
                candidates = []
                for r in range(4, 9):
                    for c in range(5, 9):
                        if total_students <= r * c <= max(total_students + 6, 40):
                            candidates.append((r, c))
                r, c = rng.choice(candidates) if candidates else (max(2, math.ceil(total_students / 6)), 6)
                return [RoomLayout("hall_ac_101", "Examination Hall AC-101", rows=r, cols=c, bench_capacity=1)]
            num_halls = max(2, math.ceil(total_students / 50))
            target_total = math.ceil(total_students * rng.uniform(1.05, 1.15))
            base_per_hall = math.ceil(target_total / num_halls)
            rooms = []
            for i in range(num_halls):
                r_id = f"hall_ac_{210 + i}"
                r_name = f"Examination Hall AC-{210 + i}"
                candidates = [(r, c) for r in range(5, 10) for c in range(6, 11) if abs(r * c - base_per_hall) <= 7]
                r, c = rng.choice(candidates) if candidates else (6, 9)
                rooms.append(RoomLayout(r_id, r_name, rows=r, cols=c, bench_capacity=1))
            while sum(rm.total_seats for rm in rooms) < total_students:
                idx = rng.randint(0, len(rooms) - 1)
                rooms[idx].rows += 1
                rooms[idx].total_seats = rooms[idx].rows * rooms[idx].cols * rooms[idx].bench_capacity
            return rooms

from exporter import (
    export_seating_to_excel, 
    export_seating_to_pdf,
    export_college_format_excel,
    export_college_format_csv
)
try:
    import sample_data
    importlib.reload(sample_data)
    from sample_data import (
        get_default_students_dataframe, 
        get_dav_college_roster_df,
        get_sample_30_students_df,
        get_sample_300_students_df,
        generate_sample_files
    )
    get_dav_college_rooms = getattr(sample_data, "get_dav_college_rooms")
except ImportError:
    import sample_data
    get_default_students_dataframe = getattr(sample_data, "get_default_students_dataframe")
    get_dav_college_roster_df = getattr(sample_data, "get_dav_college_roster_df")
    get_dav_college_rooms = getattr(sample_data, "get_dav_college_rooms")
    generate_sample_files = getattr(sample_data, "generate_sample_files")
    def get_sample_30_students_df():
        df = get_dav_college_roster_df()
        return df.head(30) if len(df) >= 30 else df
    def get_sample_300_students_df():
        df = get_dav_college_roster_df()
        return df.head(300) if len(df) >= 300 else df


# ---------------- PAGE CONFIGURATION ----------------
st.set_page_config(
    page_title="AI Based Examination Seating Arrangement System",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Inject custom CSS
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# ---------------- SESSION STATE INITIALIZATION ----------------
if "students_df" not in st.session_state:
    st.session_state.students_df = get_dav_college_roster_df()

if "room_dim_ver" not in st.session_state:
    st.session_state.room_dim_ver = 0

if "rooms" not in st.session_state:
    st.session_state.rooms = generate_adaptive_rooms(
        len(get_dav_college_roster_df()), seed=42
    )

if "seed" not in st.session_state:
    st.session_state.seed = 42

if "allocation_result" not in st.session_state:
    st.session_state.allocation_result = None

if "last_uploaded_files" not in st.session_state:
    st.session_state.last_uploaded_files = []

if "selected_student_info" not in st.session_state:
    st.session_state.selected_student_info = None

if "is_admin" not in st.session_state:
    st.session_state.is_admin = False

if "exam_start_time" not in st.session_state:
    st.session_state.exam_start_time = datetime.time(9, 30)

if "exam_end_time" not in st.session_state:
    st.session_state.exam_end_time = datetime.time(12, 30)

if "exam_title" not in st.session_state:
    st.session_state.exam_title = "Final Semester Examination 2026"

if "exam_timings" not in st.session_state:
    st.session_state.exam_timings = "Morning (09:30 AM - 12:30 PM)"


def get_current_students_df() -> pd.DataFrame:
    """Return a guaranteed DataFrame for session-state roster operations."""
    current_df = st.session_state.get("students_df")
    return current_df if isinstance(current_df, pd.DataFrame) else pd.DataFrame()


def sync_examination_timings(new_timings: str):
    """Synchronize updated examination timings across session state, roster, grid allocations, and active selection."""
    st.session_state.exam_timings = new_timings
    df_cur = get_current_students_df()
    if not df_cur.empty:
        st.session_state.students_df["timings"] = new_timings
        st.session_state.students_df["session"] = new_timings

    # Synchronize all allocated candidates in the seating grid
    if st.session_state.get("allocation_result") and isinstance(st.session_state.allocation_result.get("rooms"), dict):
        for room_data in st.session_state.allocation_result["rooms"].values():
            grid = room_data.get("grid")
            if grid is not None:
                for r in range(grid.shape[0]):
                    for c in range(grid.shape[1]):
                        seat = grid[r, c]
                        if seat is not None and isinstance(seat, dict):
                            seat["timings"] = new_timings
                            seat["session"] = new_timings

    # Synchronize currently inspected student profile if open
    if st.session_state.get("selected_student_info") and isinstance(st.session_state.selected_student_info, dict):
        if "cand" in st.session_state.selected_student_info and isinstance(st.session_state.selected_student_info["cand"], dict):
            st.session_state.selected_student_info["cand"]["timings"] = new_timings
            st.session_state.selected_student_info["cand"]["session"] = new_timings

if "admin_user" not in st.session_state:
    st.session_state.admin_user = ""


def render_admin_login_form(location_key: str):
    """Render Admin Login form with only Username and Password for the Teacher Incharge."""
    with st.form(f"admin_login_form_{location_key}"):
        st.markdown("##### 🔑 University Teacher Incharge Login")
        st.caption("Only the teacher incharge of the seating plan arrangement can upload rosters and shuffle seats.")
        username = st.text_input("Username", key=f"login_user_{location_key}", placeholder="Enter Incharge Username")
        password = st.text_input("Password", type="password", key=f"login_pass_{location_key}", placeholder="Enter Password")
        submitted = st.form_submit_button("🔐 Login as Teacher Incharge", use_container_width=True, type="primary")
        if submitted:
            if verify_admin_credentials(username, password):
                st.session_state.is_admin = True
                st.session_state.admin_user = username.strip()
                st.toast(f"Welcome, Teacher Incharge ({st.session_state.admin_user})!", icon="✅")
                st.rerun()
            else:
                st.error("❌ Invalid Username or Password. Please try again.")
        if not admin_login_configured():
            st.caption("⚠️ *No incharge accounts are configured. Add `SEATING_ADMIN_USER` and `SEATING_ADMIN_PASS` (or an `[admins]` table) to the app secrets.*")


def run_seating_shuffling():
    """Runs the Fisher-Yates Shuffling & Alternating Department Seating Engine."""
    if st.session_state.students_df is None or len(st.session_state.students_df) == 0:
        st.session_state.allocation_result = None
        return

    required_columns = {"roll_no", "name", "department"}
    missing_columns = required_columns.difference(st.session_state.students_df.columns)
    if missing_columns:
        st.session_state.allocation_result = None
        st.error(f"Candidate roster is missing required columns: {', '.join(sorted(missing_columns))}")
        return

    # Auto-scale rooms if student count exceeds current capacity
    st.session_state.rooms = auto_scale_rooms(st.session_state.rooms, len(st.session_state.students_df))

    try:
        arranger = SeatingArranger(
            students_df=st.session_state.students_df,
            rooms=st.session_state.rooms,
            seed=st.session_state.seed
        )
        if hasattr(arranger, "arrange"):
            result = arranger.arrange()
        else:
            result = arranger.solve()
        st.session_state.allocation_result = result
        # Stamp active examination timings onto all allocated candidates in the rooms grid
        if result and isinstance(result.get("rooms"), dict):
            for room_data in result["rooms"].values():
                grid = room_data.get("grid")
                if grid is not None:
                    for r in range(grid.shape[0]):
                        for c in range(grid.shape[1]):
                            seat = grid[r, c]
                            if seat is not None and isinstance(seat, dict):
                                seat["timings"] = st.session_state.exam_timings
                                seat["session"] = st.session_state.exam_timings
    except (TypeError, ValueError, KeyError) as exc:
        st.session_state.allocation_result = None
        st.error(f"Unable to generate a seating arrangement: {exc}")


# Ensure arrangement is calculated initially
if st.session_state.allocation_result is None:
    run_seating_shuffling()


# ---------------- SIDEBAR CONFIGURATION ----------------
exam_title = st.session_state.exam_title
exam_session = st.session_state.exam_timings

with st.sidebar:
    st.markdown("### 🔐 Teacher Incharge Portal")
    if not st.session_state.is_admin:
        st.info("Only the University Teacher Incharge can upload rosters and shuffle seats.")
        render_admin_login_form("sidebar")
        st.markdown("---")
        st.caption("🔒 Admin controls (Upload, Reshuffle, Room Resizing) are locked.")
        
        # Display Live Clock & Current Exam Timing for Viewers
        now_time_str = datetime.datetime.now().strftime("%I:%M:%S %p")
        st.markdown(f"""
        <div style="background:linear-gradient(135deg, #0f172a, #1e293b); border:1px solid #38bdf8; border-radius:10px; padding:10px; text-align:center; font-family:'JetBrains Mono', monospace; margin-top:10px;">
            <div style="font-size:0.72rem; text-transform:uppercase; letter-spacing:0.05em; color:#94a3b8;">🕒 Live System Clock</div>
            <div style="font-size:1.25rem; font-weight:800; color:#38bdf8; margin:2px 0;">{now_time_str}</div>
            <div style="font-size:0.75rem; color:#cbd5e1;">Active Exam Timing:<br/><b style="color:#ffffff; font-size:0.88rem;">{st.session_state.exam_timings}</b></div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.success(f"Logged in as: **{st.session_state.admin_user}**")
        if st.button("🚪 Logout", use_container_width=True, key="sb_logout_btn"):
            st.session_state.is_admin = False
            st.session_state.admin_user = ""
            st.toast("Logged out.", icon="🚪")
            st.rerun()

        st.markdown("---")
        st.markdown("### ⚙️ Examination Controls")
        
        exam_title_input = st.text_input("Examination Name", value=st.session_state.exam_title)
        if exam_title_input != st.session_state.exam_title:
            st.session_state.exam_title = exam_title_input
            exam_title = exam_title_input

        # ---------------- CLOCK & EXAMINATION TIMING ADJUSTER ----------------
        st.markdown("### ⏰ Clock & Timing Adjuster")
        st.caption("Adjust examination start and end times anytime:")

        now_time_str = datetime.datetime.now().strftime("%I:%M:%S %p")
        st.markdown(f"""
        <div style="background:linear-gradient(135deg, #0f172a, #1e293b); border:1px solid #38bdf8; border-radius:10px; padding:10px; text-align:center; font-family:'JetBrains Mono', monospace; margin-bottom:10px;">
            <div style="font-size:0.72rem; text-transform:uppercase; letter-spacing:0.05em; color:#94a3b8;">🕒 System Clock</div>
            <div style="font-size:1.25rem; font-weight:800; color:#38bdf8; margin:2px 0;">{now_time_str}</div>
            <div style="font-size:0.75rem; color:#cbd5e1;">Active Exam Timing:<br/><b style="color:#ffffff; font-size:0.88rem;">{st.session_state.exam_timings}</b></div>
        </div>
        """, unsafe_allow_html=True)

        timing_mode = st.radio("Timing Mode:", ["🕒 Clock Time Picker", "⚡ Session Presets"], index=0, key="timing_adjust_mode", horizontal=True)

        if timing_mode == "🕒 Clock Time Picker":
            col_t1, col_t2 = st.columns(2)
            with col_t1:
                picked_start = st.time_input("Start Time", value=st.session_state.exam_start_time, key="clock_start_time_picker")
            with col_t2:
                picked_end = st.time_input("End Time", value=st.session_state.exam_end_time, key="clock_end_time_picker")

            picked_timings_str = f"{picked_start.strftime('%I:%M %p')} - {picked_end.strftime('%I:%M %p')}"

            # Calculate duration
            t1_mins = picked_start.hour * 60 + picked_start.minute
            t2_mins = picked_end.hour * 60 + picked_end.minute
            diff_mins = t2_mins - t1_mins if t2_mins >= t1_mins else (t2_mins + 24 * 60 - t1_mins)
            dur_h, dur_m = divmod(diff_mins, 60)
            st.caption(f"⏳ **Exam Duration:** `{dur_h} hr {dur_m:02d} min`")

            if picked_start != st.session_state.exam_start_time or picked_end != st.session_state.exam_end_time:
                st.session_state.exam_start_time = picked_start
                st.session_state.exam_end_time = picked_end
                sync_examination_timings(picked_timings_str)
                st.toast(f"Examination timing updated to {picked_timings_str}!", icon="⏰")
                st.rerun()
        else:
            preset_options = [
                "Morning (09:30 AM - 12:30 PM)",
                "Afternoon (02:00 PM - 05:00 PM)",
                "Evening (05:30 PM - 08:30 PM)"
            ]
            preset_idx = 0
            if "Afternoon" in st.session_state.exam_timings:
                preset_idx = 1
            elif "Evening" in st.session_state.exam_timings:
                preset_idx = 2

            selected_preset = st.selectbox("Choose Preset Session", preset_options, index=preset_idx, key="clock_preset_selector")
            if selected_preset != st.session_state.exam_timings:
                if "09:30" in selected_preset:
                    st.session_state.exam_start_time = datetime.time(9, 30)
                    st.session_state.exam_end_time = datetime.time(12, 30)
                elif "02:00" in selected_preset:
                    st.session_state.exam_start_time = datetime.time(14, 0)
                    st.session_state.exam_end_time = datetime.time(17, 0)
                elif "05:30" in selected_preset:
                    st.session_state.exam_start_time = datetime.time(17, 30)
                    st.session_state.exam_end_time = datetime.time(20, 30)
                sync_examination_timings(selected_preset)
                st.toast(f"Examination preset updated to {selected_preset}!", icon="⏰")
                st.rerun()

        exam_session = st.session_state.exam_timings
        
        st.markdown("---")
        st.markdown("### 🎲 Shuffling Controls")
        st.caption("Fisher-Yates random permutation with row-column alternating department constraints.")
        
        col_s1, col_s2 = st.columns([2, 1])
        with col_s1:
            seed_val = st.number_input("Random Seed", value=int(st.session_state.seed), step=1)
            if seed_val != st.session_state.seed:
                st.session_state.seed = int(seed_val)
                run_seating_shuffling()
        with col_s2:
            st.write("")
            st.write("")
            if st.button("🎲 Reshuffle", use_container_width=True, help="Generate new random Fisher-Yates arrangement"):
                st.session_state.seed = random.randint(1000, 999999)
                run_seating_shuffling()
                st.toast(f"Seating reshuffled with seed {st.session_state.seed}", icon="🎲")
                st.rerun()

        st.markdown("---")
        st.markdown("### 🏛️ Examination Rooms & Capacity")
        
        # Dynamic Seating Metrics Card
        total_cand = len(st.session_state.students_df) if st.session_state.students_df is not None else 0
        total_st = sum(r.total_seats for r in st.session_state.rooms) if st.session_state.rooms else 0
        spare_seats = max(0, total_st - total_cand)
        pct_fill = f"{(total_cand / total_st * 100):.1f}%" if total_st > 0 else "0%"
        
        st.markdown(f"""
        <div style="background:#f8fafc; border:1px solid #cbd5e1; border-radius:10px; padding:10px; margin-bottom:10px;">
            <div style="font-weight:700; color:#1e293b; font-size:0.85rem;">📊 Dynamic Seat Capacity Status</div>
            <div style="font-size:0.75rem; color:#475569; margin-top:4px; line-height:1.4;">
                • <b>Students:</b> {total_cand} candidates<br/>
                • <b>Total Seats:</b> <span style="color:#0284c7; font-weight:700;">{total_st}</span> across {len(st.session_state.rooms)} hall(s)<br/>
                • <b>Empty Desks:</b> {spare_seats} buffer seats<br/>
                • <b>Capacity Utilization:</b> {pct_fill}
            </div>
        </div>
        """, unsafe_allow_html=True)

        if st.button("🔄 Auto-Adjust Seats to Data Size", use_container_width=True, type="secondary", help="Dynamically adjust room count and seat dimensions to match uploaded student dataset with an optimal buffer."):
            st.session_state.rooms = generate_adaptive_rooms(total_cand, seed=st.session_state.seed)
            st.session_state.room_dim_ver += 1
            run_seating_shuffling()
            st.toast(f"Dynamically adjusted to {sum(r.total_seats for r in st.session_state.rooms)} seats for {total_cand} students!", icon="🪑")
            st.rerun()

        # BATCH ROOM CONFIGURATION (CHANGE ALL ROOMS IN ONE GO)
        st.markdown("""
        <div style="background:#f0f9ff; border:1px solid #bae6fd; border-radius:10px; padding:10px; margin-top:8px; margin-bottom:12px;">
            <span style="font-weight:700; color:#0369a1; font-size:0.85rem;">⚡ BATCH CHANGE ALL ROOMS IN ONE GO</span>
            <div style="font-size:0.75rem; color:#0284c7; margin-top:2px;">Set the rows and columns for every examination class at once.</div>
        </div>
        """, unsafe_allow_html=True)
        
        col_br, col_bc = st.columns(2)
        with col_br:
            batch_rows_val = st.number_input("Rows (All Classes)", min_value=1, max_value=25, value=st.session_state.rooms[0].rows if st.session_state.rooms else 11, key="sb_batch_rows")
        with col_bc:
            batch_cols_val = st.number_input("Cols (All Classes)", min_value=1, max_value=20, value=st.session_state.rooms[0].cols if st.session_state.rooms else 6, key="sb_batch_cols")
            
        if st.button("⚡ Apply Rows & Cols to All Classes", use_container_width=True, type="primary", key="sb_btn_apply_batch"):
            for r in st.session_state.rooms:
                r.rows = int(batch_rows_val)
                r.cols = int(batch_cols_val)
                r.total_seats = int(batch_rows_val) * int(batch_cols_val) * r.bench_capacity
            st.session_state.room_dim_ver += 1
            run_seating_shuffling()
            st.toast(f"All {len(st.session_state.rooms)} halls updated to {batch_rows_val} Rows × {batch_cols_val} Columns!", icon="⚡")
            st.rerun()

        st.markdown("---")
        st.markdown("**🧪 Quick Dataset & Seating Test Presets**")
        col_t1, col_t2 = st.columns(2)
        with col_t1:
            if st.button("🧪 30 Students\n(30-40 Seats)", use_container_width=True, help="Load 30 students to test 30-40 seats random allocation in 1 hall"):
                st.session_state.students_df = get_sample_30_students_df()
                st.session_state.rooms = generate_adaptive_rooms(30, seed=st.session_state.seed)
                st.session_state.room_dim_ver += 1
                run_seating_shuffling()
                st.toast(f"Loaded 30 students! Seats adjusted to {sum(r.total_seats for r in st.session_state.rooms)} seats.", icon="🧪")
                st.rerun()
        with col_t2:
            if st.button("🧪 300 Students\n(~330 Seats)", use_container_width=True, help="Load 300 students to test multi-hall auto allocation across 6 halls"):
                st.session_state.students_df = get_sample_300_students_df()
                st.session_state.rooms = generate_adaptive_rooms(300, seed=st.session_state.seed)
                st.session_state.room_dim_ver += 1
                run_seating_shuffling()
                st.toast(f"Loaded 300 students! Scaled across {len(st.session_state.rooms)} halls.", icon="🧪")
                st.rerun()

        # Quick loader buttons for College dataset vs Mock
        if st.button("🏫 Load College Dataset (554 Students & 12 Halls)", use_container_width=True, help="Load official DAV University dataset and 12 AC Examination Halls"):
            st.session_state.students_df = get_dav_college_roster_df()
            st.session_state.rooms = generate_adaptive_rooms(
                len(get_current_students_df()), seed=st.session_state.seed
            )
            st.session_state.room_dim_ver += 1
            run_seating_shuffling()
            st.toast("Loaded 554 DAV College students across examination halls!", icon="🏫")
            st.rerun()

        if st.button("🧪 Reset to 32 Sample Students", use_container_width=True):
            st.session_state.students_df = get_default_students_dataframe()
            st.session_state.rooms = generate_adaptive_rooms(32, seed=st.session_state.seed)
            st.session_state.room_dim_ver += 1
            run_seating_shuffling()
            st.toast("Loaded 32 sample students into starter hall.", icon="🧪")
            st.rerun()

        with st.expander("Individual Room Dimensions & Capacity", expanded=False):
            for idx, r in enumerate(st.session_state.rooms):
                st.markdown(f"**Room {idx+1}: {r.name}**")
                col_r, col_c = st.columns(2)
                with col_r:
                    new_rows = st.number_input(f"Rows ({r.room_id})", min_value=1, max_value=25, value=r.rows, key=f"r_{r.room_id}_{st.session_state.room_dim_ver}")
                with col_c:
                    new_cols = st.number_input(f"Cols ({r.room_id})", min_value=1, max_value=20, value=r.cols, key=f"c_{r.room_id}_{st.session_state.room_dim_ver}")
                
                if new_rows != r.rows or new_cols != r.cols:
                    r.rows = new_rows
                    r.cols = new_cols
                    r.total_seats = new_rows * new_cols * r.bench_capacity
                    run_seating_shuffling()

            st.markdown("---")
            with st.form("add_room_form"):
                st.markdown("**Add Additional Room**")
                new_r_name = st.text_input("Room Name", value=f"Hall {chr(65 + len(st.session_state.rooms))} ({101 + len(st.session_state.rooms)})")
                c1, c2 = st.columns(2)
                with c1:
                    nr_rows = st.number_input("Rows", min_value=2, max_value=10, value=5)
                with c2:
                    nr_cols = st.number_input("Columns", min_value=2, max_value=10, value=6)
                if st.form_submit_button("➕ Add Hall"):
                    r_id = f"room_{len(st.session_state.rooms)+1}_{random.randint(100, 999)}"
                    st.session_state.rooms.append(RoomLayout(r_id, new_r_name, nr_rows, nr_cols))
                    run_seating_shuffling()
                    st.success(f"Added {new_r_name}")
                    st.rerun()

        st.markdown("---")
        if st.button("📁 Generate Test Files in Scratch Dir", use_container_width=True):
            scratch_dir = os.path.join(os.path.dirname(__file__), "sample_files")
            generate_sample_files(scratch_dir)
            st.success("Sample test files generated successfully!")


# ---------------- HERO HEADER ----------------
role_badge = (
    f'<span style="background:rgba(16,185,129,0.25); color:#10b981; border:1px solid #10b981; border-radius:20px; padding:3px 12px; font-weight:700; font-size:0.85rem; margin-left:8px;">🟢 Teacher Incharge: {st.session_state.admin_user}</span>'
    if st.session_state.is_admin
    else '<span style="background:rgba(245,158,11,0.2); color:#f59e0b; border:1px solid #f59e0b; border-radius:20px; padding:3px 12px; font-weight:700; font-size:0.85rem; margin-left:8px;">🔒 Viewer Mode (Incharge Login Required to Upload/Shuffle)</span>'
)

clock_badge = f'<span style="background:rgba(56,189,248,0.25); color:#38bdf8; border:1px solid #38bdf8; border-radius:20px; padding:3px 12px; font-weight:700; font-size:0.85rem; margin-left:8px;">⏰ Exam Timing: {st.session_state.exam_timings}</span>'

st.markdown(f"""
<div class="hero-header">
    <div class="hero-badge">⚡ Fisher-Yates Shuffling & Spatial Grid Arrangement {role_badge} {clock_badge}</div>
    <h1 class="hero-title">AI Based Examination Seating Arrangement System</h1>
    <div class="hero-subtitle">
        Dynamic anti-cheating seating arrangement with <b>Fisher-Yates Random Shuffling</b> 
        and strict <b>Row & Column Alternating Department Constraints</b>.
    </div>
</div>
""", unsafe_allow_html=True)


# ---------------- TOP METRICS BAR ----------------
total_candidates = len(st.session_state.students_df) if st.session_state.students_df is not None else 0
metrics = compute_seating_metrics(st.session_state.allocation_result or {}, total_candidates)

m1, m2, m3, m4, m5 = st.columns(5)
with m1:
    st.markdown(f"""
    <div class="metric-container">
        <div class="metric-title">Zero-Clash Accuracy</div>
        <div class="metric-value">{metrics['accuracy']}%</div>
        <div class="metric-footer">{'✅ 100% Conflict Free' if metrics['clashes'] == 0 else f'⚠️ {metrics["clashes"]} Clashes'}</div>
    </div>
    """, unsafe_allow_html=True)

with m2:
    st.markdown(f"""
    <div class="metric-container">
        <div class="metric-title">Total Candidates</div>
        <div class="metric-value">{total_candidates}</div>
        <div class="metric-footer">{metrics['assigned_seats']} Allocated Desks</div>
    </div>
    """, unsafe_allow_html=True)

with m3:
    st.markdown(f"""
    <div class="metric-container">
        <div class="metric-title">Available Desks</div>
        <div class="metric-value">{metrics['total_seats']}</div>
        <div class="metric-footer">{len(st.session_state.rooms)} Examination Rooms</div>
    </div>
    """, unsafe_allow_html=True)

with m4:
    st.markdown(f"""
    <div class="metric-container">
        <div class="metric-title">Anti-Cheat Distance</div>
        <div class="metric-value">{metrics['mean_manhattan']} <span style="font-size:0.9rem;color:#64748b;">desks</span></div>
        <div class="metric-footer">Mean Department Gap</div>
    </div>
    """, unsafe_allow_html=True)

with m5:
    st.markdown(f"""
    <div class="metric-container">
        <div class="metric-title">Seat Utilization</div>
        <div class="metric-value">{metrics['utilization']}%</div>
        <div class="metric-footer">Room Efficiency</div>
    </div>
    """, unsafe_allow_html=True)

st.write("")


# ---------------- MAIN APPLICATION TABS ----------------
# The AI model and shuffling engine theory tab has been removed per user instruction.
tab1, tab2, tab3, tab4 = st.tabs([
    "📁 Upload & Candidate Roster",
    "🪑 Seating Arrangement Grid",
    "📊 Anti-Cheating & Adjacency Audit",
    "📄 Export Seating Plans"
])


# ==============================================================================
# TAB 1: UPLOAD & CANDIDATE ROSTER
# ==============================================================================
with tab1:
    st.markdown("### 📥 Candidate Data Ingestion & File Upload")

    if not st.session_state.is_admin:
        st.warning("🔒 **Teacher Incharge Login Required:** Only the university teacher incharge of the seating plan arrangement can upload candidate rosters, remove students, or modify records.")
        l_col1, l_col2, l_col3 = st.columns([1, 2, 1])
        with l_col2:
            st.markdown("#### 🔐 Admin Login (Teacher Incharge)")
            render_admin_login_form("tab1")
    else:
        st.markdown("""
        Upload one or multiple **PDF rosters** or **Excel (.xlsx, .xls, .csv)** files. 
        The system automatically parses student records, assigns departments, and executes the 
        **Fisher-Yates Alternating Department Shuffling** immediately upon upload!
        """)

        up_col1, up_col2 = st.columns([1, 1])

        with up_col1:
            st.markdown("#### 1. Ingest Candidates (Single / Multiple PDFs or Excel)")
            uploaded_rosters = st.file_uploader(
                "Upload Candidate Rosters (PDF, Excel, CSV)",
                type=["xlsx", "xls", "csv", "pdf"],
                accept_multiple_files=True,
                key="multi_roster_uploader"
            )

            # Automatic ingestion upon file selection
            if uploaded_rosters:
                current_filenames = [f.name + str(f.size) for f in uploaded_rosters]
                if current_filenames != st.session_state.last_uploaded_files:
                    new_df, logs = parse_uploaded_files(uploaded_rosters)
                    if not new_df.empty:
                        st.session_state.students_df = new_df
                        st.session_state.last_uploaded_files = current_filenames
                        # Dynamically scale rooms and seats according to uploaded dataset size
                        st.session_state.rooms = generate_adaptive_rooms(len(new_df), seed=st.session_state.seed)
                        st.session_state.room_dim_ver += 1
                        run_seating_shuffling()
                        st.success(f"🎉 Successfully loaded & shuffled {len(new_df)} candidates from {len(uploaded_rosters)} file(s)! Dynamically adjusted capacity to {sum(r.total_seats for r in st.session_state.rooms)} seats across {len(st.session_state.rooms)} hall(s).")
                        st.rerun()
                    for log in logs:
                        st.caption(log)

                if st.button("🚀 Re-Process & Shuffled Files", use_container_width=True):
                    new_df, logs = parse_uploaded_files(uploaded_rosters)
                    if not new_df.empty:
                        st.session_state.students_df = new_df
                        st.session_state.rooms = generate_adaptive_rooms(len(new_df), seed=st.session_state.seed)
                        st.session_state.room_dim_ver += 1
                        run_seating_shuffling()
                        st.success(f"Processed {len(new_df)} candidates. Adjusted to {sum(r.total_seats for r in st.session_state.rooms)} seats across {len(st.session_state.rooms)} halls.")
                        st.rerun()
                    else:
                        st.error("No valid candidates could be parsed from the uploaded files.")
                        for log in logs:
                            st.caption(log)

        with up_col2:
            st.markdown("#### 2. Student Deletion via PDF / Excel")
            st.caption("Upload a PDF or Excel of absent, disqualified, or fee-defaulter students to remove them instantly.")
            deletion_file = st.file_uploader(
                "Upload Absentee / Disqualification File",
                type=["xlsx", "xls", "csv", "pdf"],
                accept_multiple_files=False,
                key="deletion_file_uploader"
            )

            if deletion_file:
                if st.button("🗑️ Remove Matching Students & Re-Shuffle", use_container_width=True):
                    current_df = get_current_students_df()
                    up_df, del_df, msg = process_deletion_file(
                        deletion_file.getvalue(),
                        deletion_file.name,
                        current_df
                    )
                    if not del_df.empty:
                        st.session_state.students_df = up_df
                        st.session_state.rooms = generate_adaptive_rooms(len(up_df), seed=st.session_state.seed)
                        st.session_state.room_dim_ver += 1
                        run_seating_shuffling()
                        st.success(msg)
                        with st.expander("View Removed Candidates", expanded=True):
                            st.dataframe(del_df[["roll_no", "name", "department"]], use_container_width=True)
                        st.rerun()
                    else:
                        st.info(msg)

        # ---------------- 3. ADD SINGLE STUDENT DATA MANUALLY ----------------
        st.markdown("---")
        st.markdown("#### 👤 3. Add Single Student Data Manually")
        st.caption("Manually register an individual candidate with full academic details and immediately assign a conflict-free seat:")

        with st.form("manual_add_student_prominent_form"):
            col_m1, col_m2 = st.columns(2)
            with col_m1:
                new_roll = st.text_input("Registration / Roll No. *", placeholder="e.g. 12300540 or STU2026101")
                new_name = st.text_input("Candidate Full Name *", placeholder="e.g. Rahul Sharma")

                # Fetch available departments from current roster + standard options
                current_depts = sorted(list(get_current_students_df()["department"].dropna().unique())) if not get_current_students_df().empty else []
                dept_choices = current_depts if current_depts else ["CSE", "ECE", "MECH", "CIVIL", "EE", "IT", "MBA", "BCA", "BBA"]
                if "Other (Enter Custom)" not in dept_choices:
                    dept_choices.append("Other (Enter Custom)")

                selected_dept = st.selectbox("Department / Program *", dept_choices)
                if selected_dept == "Other (Enter Custom)":
                    new_dept = st.text_input("Enter Custom Department Name", placeholder="e.g. BIOTECH")
                else:
                    new_dept = selected_dept

            with col_m2:
                new_course_code = st.text_input("Course Code *", value="CSA401", placeholder="e.g. CSA401")
                new_course_name = st.text_input("Course Title / Subject *", value="Artificial Intelligence", placeholder="e.g. Artificial Intelligence")

                col_sub1, col_sub2 = st.columns(2)
                with col_sub1:
                    new_sec = st.selectbox("Class Section", ["A", "B", "C", "D"], index=0)
                with col_sub2:
                    new_sem = st.selectbox("Semester", ["Sem-1", "Sem-2", "Sem-3", "Sem-4", "Sem-5", "Sem-6", "Sem-7", "Sem-8"], index=5)

            st.write("")
            submit_add = st.form_submit_button("➕ Add Student & Re-Allocate Seating", use_container_width=True, type="primary")

            if submit_add:
                new_roll_clean = str(new_roll).strip()
                new_name_clean = str(new_name).strip() or "Unnamed Student"
                new_dept_clean = str(new_dept).strip().upper() or "GEN"
                new_code_clean = str(new_course_code).strip().upper() or "EXAM101"
                new_course_clean = str(new_course_name).strip() or "Examination Subject"

                if not new_roll_clean:
                    st.error("❌ Registration / Roll Number is required.")
                else:
                    roster_df = get_current_students_df()
                    existing_rolls = set(roster_df["roll_no"].astype(str).str.strip().str.upper()) if not roster_df.empty else set()

                    if new_roll_clean.upper() in existing_rolls:
                        st.error(f"❌ Student with Roll No. '{new_roll_clean}' already exists in the roster.")
                    else:
                        new_student_record = {
                            "roll_no": new_roll_clean,
                            "name": new_name_clean,
                            "department": new_dept_clean,
                            "program_name": new_dept_clean,
                            "course_code": new_code_clean,
                            "course_name": new_course_clean,
                            "subject": new_course_clean,
                            "section": new_sec,
                            "semester": new_sem,
                            "session": st.session_state.exam_timings,
                            "timings": st.session_state.exam_timings,
                            "centre": "Academic Block - I (C-1)",
                            "doe": datetime.date.today().strftime("%Y-%m-%d")
                        }
                        st.session_state.students_df = pd.concat([roster_df, pd.DataFrame([new_student_record])], ignore_index=True)
                        run_seating_shuffling()
                        st.toast(f"Added {new_name_clean} ({new_roll_clean}) to {new_dept_clean}!", icon="🎉")
                        st.success(f"🎉 Successfully registered **{new_name_clean}** (Roll: `{new_roll_clean}`, Dept: **{new_dept_clean}**). Seating arrangement instantly re-allocated!")
                        st.rerun()

    st.markdown("---")

    # Quick search & department filter
    q1, q2, q3 = st.columns([2, 1, 1])
    with q1:
        search_query = st.text_input("🔍 Search roster by Roll No, Name, or Department", "")
    with q2:
        roster_df = get_current_students_df()
        dept_options = ["All"] + sorted(list(roster_df["department"].unique())) if not roster_df.empty else ["All"]
        dept_filter = st.selectbox("Filter Department", dept_options)
    with q3:
        st.write("")
        st.write("")
        if st.session_state.is_admin:
            if st.button("🔄 Reset to Default Test Data", use_container_width=True):
                st.session_state.students_df = get_default_students_dataframe()
                run_seating_shuffling()
                st.toast("Restored default 32 candidate roster", icon="🔄")
                st.rerun()

    # Roster display
    display_df = get_current_students_df().copy()
    if search_query:
        mask = (
            display_df["roll_no"].str.contains(search_query, case=False, na=False) |
            display_df["name"].str.contains(search_query, case=False, na=False) |
            display_df["department"].str.contains(search_query, case=False, na=False)
        )
        display_df = display_df[mask]

    if dept_filter != "All":
        display_df = display_df[display_df["department"] == dept_filter]

    st.dataframe(display_df, use_container_width=True, height=280)

    # Individual Student Deletion (Admin only)
    if st.session_state.is_admin:
        with st.expander("🗑️ Delete Individual Candidate from Roster", expanded=False):
            roster_df = get_current_students_df()
            if not roster_df.empty:
                del_cand = st.selectbox(
                    "Choose Candidate to Remove",
                    options=roster_df["roll_no"].tolist(),
                    format_func=lambda r: f"{r} - {roster_df[roster_df['roll_no']==r]['name'].values[0]}" if not roster_df[roster_df['roll_no']==r].empty else str(r),
                    key="sb_del_cand_select"
                )
                if st.button("🗑️ Delete Selected Student & Re-Allocate", type="primary", key="btn_del_cand"):
                    st.session_state.students_df = roster_df[
                        roster_df["roll_no"] != del_cand
                    ].reset_index(drop=True)
                    run_seating_shuffling()
                    st.success(f"Removed student {del_cand} and re-shuffled remaining candidates.")
                    st.rerun()


# ==============================================================================
# TAB 2: SEATING ARRANGEMENT GRID
# ==============================================================================
with tab2:
    st.markdown("### 🪑 Examination Hall Seating Arrangement")
    
    if not st.session_state.allocation_result or not st.session_state.allocation_result.get("rooms"):
        st.warning("No seating arrangement available. Please upload candidate files or add rooms.")
    else:
        rooms_dict = st.session_state.allocation_result["rooms"]
        room_keys = list(rooms_dict.keys())
        room_names = [rooms_dict[k]["layout"].name for k in room_keys]

        # Batch configure rows and columns for all halls in one go (Admin only)
        if st.session_state.is_admin:
            with st.expander("⚡ Batch Change Rows & Columns for All Classes in One Go", expanded=False):
                st.markdown("""
                <div style="background:#eff6ff; border-left:4px solid #3b82f6; padding:10px 14px; border-radius:8px; margin-bottom:10px;">
                    <b style="color:#1d4ed8; font-size:0.95rem;">⚡ Change Rows and Columns of Every Class in One Go</b><br/>
                    <span style="font-size:0.85rem; color:#475569;">Enter new Rows and Columns below to update every examination room simultaneously and instantly re-shuffle seating:</span>
                </div>
                """, unsafe_allow_html=True)
                t2_c1, t2_c2, t2_c3, t2_c4 = st.columns([2, 2, 2, 2])
                with t2_c1:
                    t2_new_rows = st.number_input("Rows for All Classes", min_value=1, max_value=25, value=st.session_state.rooms[0].rows if st.session_state.rooms else 11, key="t2_b_rows")
                with t2_c2:
                    t2_new_cols = st.number_input("Columns for All Classes", min_value=1, max_value=20, value=st.session_state.rooms[0].cols if st.session_state.rooms else 6, key="t2_b_cols")
                with t2_c3:
                    st.write("")
                    st.write("")
                    if st.button("⚡ Apply All", key="t2_btn_apply_batch", use_container_width=True, type="primary"):
                        for r in st.session_state.rooms:
                            r.rows = int(t2_new_rows)
                            r.cols = int(t2_new_cols)
                            r.total_seats = int(t2_new_rows) * int(t2_new_cols) * r.bench_capacity
                        st.session_state.room_dim_ver += 1
                        run_seating_shuffling()
                        st.toast(f"All {len(st.session_state.rooms)} halls updated to {t2_new_rows} Rows × {t2_new_cols} Columns in one go!", icon="⚡")
                        st.rerun()
                with t2_c4:
                    st.write("")
                    st.write("")
                    if st.button("🔄 Auto-Fit Seats", key="t2_btn_autofit", use_container_width=True):
                        st.session_state.rooms = generate_adaptive_rooms(
                            len(get_current_students_df()), seed=st.session_state.seed
                        )
                        st.session_state.room_dim_ver += 1
                        run_seating_shuffling()
                        st.toast(f"Halls dynamically auto-scaled to {sum(r.total_seats for r in st.session_state.rooms)} seats!", icon="🪑")
                        st.rerun()

        h_col1, h_col2 = st.columns([3, 1])
        with h_col1:
            active_room_idx = st.selectbox(
                "Select Examination Hall",
                options=range(len(room_keys)),
                format_func=lambda i: f"{room_names[i]} ({rooms_dict[room_keys[i]]['layout'].rows} Rows × {rooms_dict[room_keys[i]]['layout'].cols} Columns - Capacity: {rooms_dict[room_keys[i]]['layout'].total_seats})"
            )
        with h_col2:
            st.write("")
            st.write("")
            if st.session_state.is_admin:
                if st.button("🎲 Reshuffle Arrangement", use_container_width=True, type="primary"):
                    st.session_state.seed = random.randint(1000, 999999)
                    run_seating_shuffling()
                    st.toast("Seating re-shuffled successfully!", icon="🎲")
                    st.rerun()
            else:
                st.info("🔒 Teacher Incharge Login required to shuffle")

        active_room_key = room_keys[active_room_idx]
        active_room_data = rooms_dict[active_room_key]
        room_layout = active_room_data["layout"]
        grid = active_room_data["grid"]
        rows, cols = grid.shape

        # Candidate Profile Dialog
        @st.dialog("🎓 Candidate Examination Profile")
        def show_candidate_dialog(cand, seat_code, hall_name):
            cand_name = cand.get('name', 'N/A')
            cand_roll = cand.get('roll_no', 'N/A')
            cand_prog = cand.get('program_name') or cand.get('department', 'N/A')
            cand_code = cand.get('course_code') or cand.get('subject', 'N/A')
            cand_cname = cand.get('course_name') or cand.get('subject', 'N/A')
            cand_sec = cand.get('section', 'N/A')
            cand_sem = cand.get('semester', 'N/A')
            cand_time = st.session_state.exam_timings
            cand['timings'] = st.session_state.exam_timings
            cand['session'] = st.session_state.exam_timings

            st.markdown(f"""
            <div style="background: linear-gradient(135deg, #1e1b4b, #312e81); border-radius:12px; padding:1.2rem; color:white; margin-bottom:1rem; border-left:5px solid #38bdf8;">
                <div style="font-size:0.75rem; text-transform:uppercase; letter-spacing:0.08em; color:#38bdf8; font-weight:700;">Candidate Examination Details</div>
                <h2 style="margin:0.25rem 0; color:#ffffff; font-size:1.6rem;">{cand_name}</h2>
                <div style="font-size:0.95rem; color:#cbd5e1;">Registration / Roll No: <b style="color:#ffffff; font-family:'JetBrains Mono', monospace; font-size:1.15rem; background:rgba(255,255,255,0.15); padding:2px 8px; border-radius:4px;">{cand_roll}</b></div>
            </div>
            """, unsafe_allow_html=True)
            col1, col2 = st.columns(2)
            with col1:
                st.markdown(f"**🏛️ Department / Program:**<br/>`{cand_prog}`", unsafe_allow_html=True)
                st.markdown(f"**📚 Course Code & Name:**<br/>`{cand_code}` - {cand_cname}", unsafe_allow_html=True)
                st.markdown(f"**🏷️ Class Section:** `{cand_sec}`")
            with col2:
                st.markdown(f"**🏢 Examination Hall:** `{hall_name}`")
                st.markdown(f"**🪑 Assigned Desk Code:** `{seat_code}`")
                st.markdown(f"**📅 Semester:** `Sem {cand_sem}`")
                st.markdown(f"**⏰ Exam Timing:** `{st.session_state.exam_timings}`")
            st.write("")
            if st.button("Close Profile", use_container_width=True):
                st.rerun()

        # Front of Hall blackboard
        st.markdown(f"""
        <div class="room-podium">
            ▲▲▲ {room_layout.name} - FRONT OF EXAMINATION HALL / PODIUM / BLACKBOARD ▲▲▲
            <div style="font-size:0.82rem; font-weight:600; color:#bae6fd; margin-top:4px;">
                ⏰ Active Examination Timing: <span style="color:#ffffff; font-weight:800; background:rgba(255,255,255,0.18); padding:2px 8px; border-radius:4px;">{st.session_state.exam_timings}</span> &bull; Session: <b>{st.session_state.exam_title}</b>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.caption("ℹ️ **Candidate names are hidden on desk cards:** Each desk shows strictly the student's **Registration Number (Roll No.)**. Click on any Registration Number to inspect the candidate's full profile (Name, Department, Course, Section, Semester).")

        # Department styling helper
        def get_dept_classes(dept: str):
            d = (dept or "").upper()
            if "CS" in d:
                return "dept-cs", "dept-badge-cs"
            elif "EE" in d:
                return "dept-ee", "dept-badge-ee"
            elif "ME" in d or "MECH" in d:
                return "dept-me", "dept-badge-me"
            elif "CE" in d or "CIVIL" in d:
                return "dept-ce", "dept-badge-ce"
            else:
                return "dept-generic", "dept-badge-generic"

        # Build visual 2D Grid
        # NOTE: Candidate names are intentionally omitted from desk cards per requirements.
        # Only the Registration / Roll Number is shown; clicking it opens full candidate details.
        for r in range(rows):
            cols_ui = st.columns(cols)
            for c in range(cols):
                seat = grid[r, c]
                seat_code = f"Row {r+1} - Desk {c+1}"
                compact_code = f"R{r+1}-C{c+1}"

                with cols_ui[c]:
                    if seat is not None and isinstance(seat, dict):
                        dept_name = seat.get("department", "GEN")
                        card_class, badge_class = get_dept_classes(dept_name)
                        roll_no = seat.get('roll_no')

                        st.markdown(f"""
                        <div class="seat-card {card_class}" style="min-height:68px; padding:6px; margin-bottom:4px;">
                            <div class="seat-code" style="display:flex; justify-content:space-between; align-items:center; border-bottom:1px dashed rgba(0,0,0,0.15); padding-bottom:2px;">
                                <span>{compact_code}</span>
                                <span class="seat-dept {badge_class}" style="font-size:0.62rem; padding:1px 5px;">{dept_name[:8]}</span>
                            </div>
                            <div class="seat-roll" style="font-size:0.95rem; font-weight:800; color:#0f172a; margin:4px 0 2px 0;">{roll_no}</div>
                        </div>
                        """, unsafe_allow_html=True)

                        # Interactive button showing strictly the student registration number
                        if st.button(f"🔍 {roll_no}", key=f"seat_btn_{active_room_key}_{r}_{c}", use_container_width=True, help=f"Click to inspect details of student {roll_no} | Exam Timing: {st.session_state.exam_timings}"):
                            seat["timings"] = st.session_state.exam_timings
                            seat["session"] = st.session_state.exam_timings
                            st.session_state.selected_student_info = {
                                "cand": seat,
                                "seat_code": seat_code,
                                "hall_name": room_layout.name
                            }
                            show_candidate_dialog(seat, seat_code, room_layout.name)
                    else:
                        st.markdown(f"""
                        <div class="seat-card seat-empty" style="min-height:68px; padding:6px; margin-bottom:4px;">
                            <div class="seat-code">{compact_code}</div>
                            <div style="font-size:0.8rem; color:#94a3b8; font-weight:600; margin-top:10px;">[ VACANT ]</div>
                        </div>
                        """, unsafe_allow_html=True)
                        st.button("Vacant", key=f"empty_{active_room_key}_{r}_{c}", disabled=True, use_container_width=True)

        # Selected Candidate Detail Banner (if active)
        selected_student_info = st.session_state.get("selected_student_info")
        if isinstance(selected_student_info, dict):
            s_info = selected_student_info
            c_data = s_info["cand"]
            c_data["timings"] = st.session_state.exam_timings
            c_data["session"] = st.session_state.exam_timings
            st.markdown(f"""
            <div style="background:#ffffff; border:2px solid #0284c7; border-radius:14px; padding:1.2rem; margin:1.2rem 0; box-shadow:0 8px 25px -5px rgba(2, 132, 199, 0.15);">
                <div style="display:flex; justify-content:space-between; align-items:center; border-bottom:1px solid #e2e8f0; padding-bottom:8px; margin-bottom:10px;">
                    <div>
                        <span style="background:#0284c7; color:#ffffff; font-size:0.75rem; font-weight:700; padding:2px 8px; border-radius:10px; text-transform:uppercase;">Student Profile Inspector</span>
                        <h3 style="margin:0.25rem 0 0 0; color:#0f172a; font-size:1.45rem;">{c_data.get('name', 'N/A')}</h3>
                    </div>
                    <div style="text-align:right;">
                        <span style="font-size:0.8rem; color:#64748b;">Assigned Location</span>
                        <div style="font-size:1.15rem; font-weight:800; color:#0f172a;">{s_info['seat_code']} &bull; {s_info['hall_name']}</div>
                    </div>
                </div>
                <div style="display:grid; grid-template-columns: repeat(5, 1fr); gap:12px; font-size:0.9rem;">
                    <div><b style="color:#64748b;">Registration / Roll:</b><br/><code style="font-size:1.05rem; font-weight:700; color:#0f172a;">{c_data.get('roll_no', '-')}</code></div>
                    <div><b style="color:#64748b;">Department / Program:</b><br/><b>{c_data.get('program_name') or c_data.get('department', '-')}</b></div>
                    <div><b style="color:#64748b;">Course Code & Name:</b><br/>{c_data.get('course_code', '')} - {c_data.get('course_name') or c_data.get('subject', '-')}</div>
                    <div><b style="color:#64748b;">Section & Semester:</b><br/>Section <b>{c_data.get('section', '-')}</b> &bull; Sem {c_data.get('semester', '-')}</div>
                    <div><b style="color:#64748b;">Examination Timing:</b><br/><span style="color:#0284c7; font-weight:700; font-size:0.95rem;">⏰ {st.session_state.exam_timings}</span></div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            if st.button("✖️ Dismiss Selected Student Details", key="dismiss_cand_info"):
                st.session_state.selected_student_info = None
                st.rerun()

        st.markdown("---")

        # Live Interactive Seat Swapping Tool
        st.markdown("#### 🔄 Live Desk Swapping Tool (Manual Seating Override)")
        if not st.session_state.is_admin:
            st.info("🔒 **Teacher Incharge Access Required:** Manual desk swapping and seating overrides are restricted to the university teacher incharge.")
        else:
            st.caption("Swap any two students interactively without affecting the rest of the arrangement:")

            all_desk_codes = [f"R{r+1}-C{c+1}" for r in range(rows) for c in range(cols)]
            s_c1, s_c2, s_c3 = st.columns([2, 2, 1])

            with s_c1:
                swap_desk_a = st.selectbox("Select Desk 1", all_desk_codes, index=0, key="swap_a")
            with s_c2:
                swap_desk_b = st.selectbox("Select Desk 2", all_desk_codes, index=min(1, len(all_desk_codes)-1), key="swap_b")
            with s_c3:
                st.write("")
                st.write("")
                if st.button("🔀 Swap Desks", use_container_width=True):
                    r1, c1 = int(swap_desk_a.split("-")[0][1:]) - 1, int(swap_desk_a.split("-")[1][1:]) - 1
                    r2, c2 = int(swap_desk_b.split("-")[0][1:]) - 1, int(swap_desk_b.split("-")[1][1:]) - 1

                    grid[r1, c1], grid[r2, c2] = grid[r2, c2], grid[r1, c1]
                    
                    # Re-check clashes
                    roster_df = get_current_students_df()
                    c_count, c_details = SeatingArranger(
                        roster_df, st.session_state.rooms
                    ).calculate_clashes(grid)
                    active_room_data["clash_count"] = c_count
                    active_room_data["clashes"] = c_details
                    st.session_state.allocation_result["total_clashes"] = sum(
                        r["clash_count"] for r in rooms_dict.values()
                    )
                    st.toast(f"Swapped {swap_desk_a} with {swap_desk_b}!", icon="🔀")
                    st.rerun()


# ==============================================================================
# TAB 3: ANTI-CHEATING & ADJACENCY AUDIT
# ==============================================================================
with tab3:
    st.markdown("### 📊 Anti-Cheating & Department Alternation Audit")
    
    total_clashes = st.session_state.allocation_result.get("total_clashes", 0) if st.session_state.allocation_result else 0
    clashes_list = st.session_state.allocation_result.get("clashes_list", []) if st.session_state.allocation_result else []

    if total_clashes == 0:
        st.success("🎉 ZERO CLASHES: The Row & Column Alternating Department Condition is 100% satisfied across all halls!")
    else:
        st.error(f"⚠️ {total_clashes} adjacent same-department seating conflict(s) detected:")
        st.dataframe(pd.DataFrame(clashes_list), use_container_width=True)

    st.markdown("---")

    chart_c1, chart_c2 = st.columns(2)

    with chart_c1:
        st.markdown("#### Candidate Distribution by Department")
        chart_roster_df = get_current_students_df()
        if not chart_roster_df.empty:
            dept_counts = chart_roster_df["department"].value_counts().reset_index()
            dept_counts.columns = ["Department", "Candidates"]
            fig_pie = px.pie(
                dept_counts,
                names="Department",
                values="Candidates",
                hole=0.45,
                color_discrete_sequence=px.colors.qualitative.Bold
            )
            fig_pie.update_layout(height=280, margin=dict(l=10, r=10, t=20, b=10))
            st.plotly_chart(fig_pie, use_container_width=True)

    with chart_c2:
        st.markdown("#### Examination Room Capacity vs Occupancy")
        if st.session_state.allocation_result and st.session_state.allocation_result.get("rooms"):
            room_stats = []
            for r_id, r_info in st.session_state.allocation_result["rooms"].items():
                r_layout = r_info["layout"]
                grid = r_info["grid"]
                occ = sum(1 for r in range(grid.shape[0]) for c in range(grid.shape[1]) if grid[r, c] is not None)
                room_stats.append({
                    "Room": r_layout.name,
                    "Occupied": occ,
                    "Capacity": r_layout.total_seats
                })
            df_rstats = pd.DataFrame(room_stats)
            fig_bar = px.bar(
                df_rstats,
                x="Room",
                y=["Occupied", "Capacity"],
                barmode="group",
                color_discrete_sequence=["#06b6d4", "#cbd5e1"]
            )
            fig_bar.update_layout(height=280, margin=dict(l=10, r=10, t=20, b=10))
            st.plotly_chart(fig_bar, use_container_width=True)


# ==============================================================================
# TAB 4: EXPORT SEATING PLANS
# ==============================================================================
with tab4:
    st.markdown("### 📄 Examination Documents & Official Exports")
    st.markdown("Download print-ready seating plans, official college workbooks, and academic reports.")

    st.markdown("""
    <div style="background:linear-gradient(135deg, #1e1b4b, #312e81); border-radius:14px; padding:1.4rem; color:white; margin-bottom:1.5rem; border-left:6px solid #38bdf8; box-shadow:0 10px 25px -5px rgba(30,27,75,0.3);">
        <span style="background:rgba(56,189,248,0.2); color:#38bdf8; font-size:0.75rem; font-weight:700; padding:3px 10px; border-radius:20px; text-transform:uppercase; letter-spacing:0.05em;">Verified University Layout</span>
        <h3 style="margin:0.4rem 0 0.2rem 0; color:#ffffff; font-size:1.5rem;">🏛️ Official College Format Seating Plan</h3>
        <p style="margin:0; color:#cbd5e1; font-size:0.95rem;">
            Exact replica of your uploaded college examination plan (Academic Block - I layout). Features <b>SEATING_PLAN</b> (Aisle Row 1..N with Program, Course Code, Section, student roll numbers & room totals), <b>GRID</b> (Room vs Subject Collection Sheet), and <b>DATA</b> (Candidate Master Roster).
        </p>
    </div>
    """, unsafe_allow_html=True)

    c_exp1, c_exp2 = st.columns(2)
    with c_exp1:
        if st.session_state.allocation_result:
            exam_meta = {
                "center_name": "Academic Block - I (C-1)",
                "session_str": exam_session,
                "exam_date": "2026-07-03",
                "exam_name": exam_title
            }
            college_excel_bytes = export_college_format_excel(st.session_state.allocation_result, exam_meta=exam_meta)
            st.download_button(
                label="📥 Download Seating Plan (College Format Excel .xlsx)",
                data=college_excel_bytes,
                file_name="DAV_University_Seating_Plan_Exact_Format.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                type="primary",
                use_container_width=True
            )
    with c_exp2:
        if st.session_state.allocation_result:
            exam_meta = {
                "center_name": "Academic Block - I (C-1)",
                "session_str": exam_session,
                "exam_date": "2026-07-03",
                "exam_name": exam_title
            }
            college_csv_bytes = export_college_format_csv(st.session_state.allocation_result, exam_meta=exam_meta)
            st.download_button(
                label="📥 Download Seating Plan (College Format CSV)",
                data=college_csv_bytes,
                file_name="DAV_University_Seating_Plan.csv",
                mime="text/csv",
                use_container_width=True
            )

    st.write("")
    st.markdown("---")

    ex_c1, ex_c2 = st.columns(2)

    with ex_c1:
        st.markdown("""
        <div class="ai-card">
            <h4>📄 Official Seating Plan (PDF)</h4>
            <p>
                Generates a clean, publication-grade landscape PDF featuring 2D visual room matrices, 
                candidate roll numbers, room capacities, and invigilator signature lines.
            </p>
        </div>
        """, unsafe_allow_html=True)

        if st.session_state.allocation_result:
            pdf_bytes = export_seating_to_pdf(st.session_state.allocation_result, exam_title=exam_title)
            st.download_button(
                label="📥 Download Seating Plan PDF",
                data=pdf_bytes,
                file_name=f"Seating_Plan_{exam_title.replace(' ', '_')}.pdf",
                mime="application/pdf",
                use_container_width=True
            )

    with ex_c2:
        st.markdown("""
        <div class="ai-card">
            <h4>📊 Master Seating Workbook (Excel)</h4>
            <p>
                Comprehensive <code>.xlsx</code> workbook containing:
                <b>Sheet 1:</b> Master Candidate Roster with Room and Seat Code.
                <b>Sheet 2:</b> 2D Grid Matrix for each room.
                <b>Sheet 3:</b> Departmental Breakdown.
            </p>
        </div>
        """, unsafe_allow_html=True)

        if st.session_state.allocation_result:
            excel_bytes = export_seating_to_excel(st.session_state.allocation_result)
            st.download_button(
                label="📥 Download Master Excel (.xlsx)",
                data=excel_bytes,
                file_name=f"Exam_Seating_Master_{exam_title.replace(' ', '_')}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True
            )

    st.markdown("---")
    st.markdown("### 🎓 Complete 26-Page Academic Project Report (PDF)")
    st.markdown("Formal academic project report matching all DAV University format requirements, including Title Page, Acknowledgement, Declaration, Abstract, Chapters 1–8, Flowcharts, and References.")

    report_pdf_path = os.path.join(
        os.path.dirname(__file__),
        "AI_Based_Examination_Seating_Arrangement_System_Report.pdf"
    )
    if os.path.exists(report_pdf_path):
        with open(report_pdf_path, "rb") as rf:
            rep_bytes = rf.read()
        st.download_button(
            label="📥 Download Complete 26-Page Project Report PDF",
            data=rep_bytes,
            file_name="AI_Based_Examination_Seating_Arrangement_System_Report.pdf",
            mime="application/pdf",
            type="primary",
            use_container_width=True
        )
