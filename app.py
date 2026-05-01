# ============================================================
# app.py — MAIN APPLICATION (Teachers & Admin Staff)
# Smart Student Database Management System
# ============================================================

import streamlit as st
import sqlite3
import hashlib
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, date, timedelta
import os
import io
import json

# Optional imports with graceful fallback
try:
    from fpdf import FPDF
    FPDF_AVAILABLE = True
except ImportError:
    FPDF_AVAILABLE = False

try:
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.preprocessing import LabelEncoder
    import numpy as np
    ML_AVAILABLE = True
except ImportError:
    ML_AVAILABLE = False

# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Smart School Management",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
# GLOBAL CSS — DARK SAAS THEME
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&family=Syne:wght@400;600;700;800&family=DM+Sans:wght@300;400;500;600&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
    background-color: #070711;
    color: #e2e8f0;
}
.main { background-color: #070711; }
.stApp { background-color: #070711; }

/* ── Sidebar ── */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0c0c1a 0%, #0f0f20 100%);
    border-right: 1px solid #1a1a35;
}

/* ── Buttons ── */
.stButton > button {
    background: linear-gradient(135deg, #5b21b6, #7c3aed);
    color: white !important;
    border: none !important;
    border-radius: 8px;
    font-family: 'DM Sans', sans-serif;
    font-weight: 600;
    padding: 0.45rem 1rem;
    transition: all 0.2s ease;
}
.stButton > button:hover {
    transform: translateY(-1px);
    box-shadow: 0 4px 18px rgba(124, 58, 237, 0.45);
}

/* ── Inputs ── */
.stTextInput > div > div > input,
.stSelectbox > div > div,
.stNumberInput > div > div > input,
.stTextArea textarea,
.stDateInput > div > div > input {
    background-color: #0f0f20 !important;
    color: #e2e8f0 !important;
    border: 1px solid #252545 !important;
    border-radius: 8px !important;
}

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] {
    background-color: #0f0f20;
    border-radius: 10px 10px 0 0;
    border-bottom: 1px solid #252545;
}
.stTabs [data-baseweb="tab"] {
    color: #64748b;
    font-weight: 600;
}
.stTabs [aria-selected="true"] {
    color: #a78bfa !important;
    border-bottom: 2px solid #7c3aed !important;
}

/* ── Metric cards ── */
.kpi-card {
    background: linear-gradient(135deg, #0f0f20 0%, #141430 100%);
    border: 1px solid #252545;
    border-radius: 14px;
    padding: 1.3rem 1.5rem;
    margin-bottom: 0.8rem;
    transition: all 0.2s ease;
}
.kpi-card:hover { border-color: #5b21b6; box-shadow: 0 0 20px rgba(91,33,182,0.2); }
.kpi-label { color: #7c3aed; font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.1em; margin: 0 0 0.3rem 0; font-weight: 700; }
.kpi-value { color: #f8fafc; font-size: 2.2rem; font-weight: 800; font-family: 'Syne', sans-serif; margin: 0; }
.kpi-sub { color: #475569; font-size: 0.78rem; margin-top: 0.2rem; }

/* ── Page title ── */
.page-title {
    font-family: 'Syne', sans-serif;
    font-size: 1.9rem;
    font-weight: 800;
    background: linear-gradient(135deg, #a78bfa 0%, #818cf8 50%, #38bdf8 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 0.2rem;
}
.page-sub { color: #475569; font-size: 0.88rem; margin-bottom: 1.5rem; }

/* ── Student card ── */
.student-card {
    background: #0f0f20;
    border: 1px solid #252545;
    border-radius: 12px;
    padding: 1rem 1.2rem;
    margin-bottom: 0.6rem;
}
.student-card:hover { border-color: #7c3aed; }

/* ── Badge ── */
.badge-green { background:rgba(16,185,129,0.15); color:#10b981; border:1px solid #10b981; border-radius:20px; padding:0.2rem 0.7rem; font-size:0.75rem; font-weight:700; }
.badge-red { background:rgba(239,68,68,0.15); color:#ef4444; border:1px solid #ef4444; border-radius:20px; padding:0.2rem 0.7rem; font-size:0.75rem; font-weight:700; }
.badge-yellow { background:rgba(245,158,11,0.15); color:#f59e0b; border:1px solid #f59e0b; border-radius:20px; padding:0.2rem 0.7rem; font-size:0.75rem; font-weight:700; }
.badge-blue { background:rgba(56,189,248,0.15); color:#38bdf8; border:1px solid #38bdf8; border-radius:20px; padding:0.2rem 0.7rem; font-size:0.75rem; font-weight:700; }
.badge-purple { background:rgba(167,139,250,0.15); color:#a78bfa; border:1px solid #a78bfa; border-radius:20px; padding:0.2rem 0.7rem; font-size:0.75rem; font-weight:700; }

/* ── Chat bubbles ── */
.chat-user { background:#1e1b4b; border-radius:12px 12px 2px 12px; padding:0.7rem 1rem; margin-bottom:0.5rem; max-width:75%; margin-left:auto; }
.chat-bot { background:#0f0f20; border:1px solid #252545; border-radius:12px 12px 12px 2px; padding:0.7rem 1rem; margin-bottom:0.5rem; max-width:85%; }

/* ── Log entry ── */
.log-line {
    background:#0a0a18;
    border-left:3px solid #7c3aed;
    padding:0.4rem 0.8rem;
    margin:0.2rem 0;
    border-radius:0 6px 6px 0;
    font-family:'JetBrains Mono', monospace;
    font-size:0.78rem;
    color:#94a3b8;
}

/* ── Announcement ── */
.announcement {
    background:linear-gradient(135deg,#1e1b4b,#14143a);
    border:1px solid #3730a3;
    border-radius:12px;
    padding:1rem 1.4rem;
    margin-bottom:0.8rem;
}
.announcement h4 { color:#a78bfa; margin:0 0 0.4rem 0; font-family:'Syne',sans-serif; }
.announcement p { color:#94a3b8; margin:0; font-size:0.88rem; }

/* ── Table ── */
div[data-testid="stDataFrame"] { border-radius:10px; overflow:hidden; }

/* ── Alert ── */
.alert-info { background:rgba(56,189,248,0.08); border:1px solid #38bdf8; border-radius:8px; padding:0.7rem 1rem; color:#38bdf8; margin:0.5rem 0; }
.alert-warn { background:rgba(245,158,11,0.08); border:1px solid #f59e0b; border-radius:8px; padding:0.7rem 1rem; color:#f59e0b; margin:0.5rem 0; }
.alert-danger { background:rgba(239,68,68,0.08); border:1px solid #ef4444; border-radius:8px; padding:0.7rem 1rem; color:#ef4444; margin:0.5rem 0; }
.alert-success { background:rgba(16,185,129,0.08); border:1px solid #10b981; border-radius:8px; padding:0.7rem 1rem; color:#10b981; margin:0.5rem 0; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# CONSTANTS
# ─────────────────────────────────────────────
DB_PATH = "school_management.db"
GRADE_THRESHOLDS = {"A": 90, "B": 75, "C": 50}
SUBJECTS = ["Mathematics", "Science", "English", "Hindi", "Social Studies",
            "Computer Science", "Physical Education", "Art"]
CLASSES = ["Class 1", "Class 2", "Class 3", "Class 4", "Class 5",
           "Class 6", "Class 7", "Class 8", "Class 9", "Class 10",
           "Class 11", "Class 12"]
SECTIONS = ["A", "B", "C", "D"]
EXAM_TYPES = ["Unit Test 1", "Unit Test 2", "Mid Term", "Final Exam", "Assignment"]

# ─────────────────────────────────────────────
# DATABASE HELPERS
# ─────────────────────────────────────────────
def get_conn():
    return sqlite3.connect(DB_PATH)

def hash_pw(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

@st.cache_data(ttl=30)
def fetch_students(class_filter=None, section_filter=None, search=None):
    """Fetch students with optional filters"""
    conn = get_conn()
    query = "SELECT * FROM students WHERE is_active = 1"
    params = []
    if class_filter and class_filter != "All":
        query += " AND class = ?"; params.append(class_filter)
    if section_filter and section_filter != "All":
        query += " AND section = ?"; params.append(section_filter)
    if search:
        query += " AND (name LIKE ? OR student_id LIKE ?)"
        params.extend([f"%{search}%", f"%{search}%"])
    query += " ORDER BY name"
    df = pd.read_sql_query(query, conn, params=params)
    conn.close()
    return df

@st.cache_data(ttl=30)
def fetch_marks(class_filter=None, student_id=None):
    conn = get_conn()
    query = "SELECT * FROM marks WHERE 1=1"
    params = []
    if class_filter and class_filter != "All":
        query += " AND class = ?"; params.append(class_filter)
    if student_id:
        query += " AND student_id = ?"; params.append(student_id)
    df = pd.read_sql_query(query, conn, params=params)
    conn.close()
    return df

@st.cache_data(ttl=30)
def fetch_attendance(class_filter=None, date_filter=None):
    conn = get_conn()
    query = "SELECT * FROM attendance WHERE 1=1"
    params = []
    if class_filter and class_filter != "All":
        query += " AND class = ?"; params.append(class_filter)
    if date_filter:
        query += " AND date = ?"; params.append(str(date_filter))
    df = pd.read_sql_query(query, conn, params=params)
    conn.close()
    return df

def log_activity(actor, action, target=""):
    try:
        conn = get_conn()
        conn.execute(
            "INSERT INTO activity_logs (actor, action, target, timestamp) VALUES (?,?,?,?)",
            (actor, action, target, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        )
        conn.commit()
        conn.close()
    except:
        pass

def calculate_grade(marks, total):
    """Return grade letter based on percentage."""
    if total == 0:
        return "N/A"
    pct = (marks / total) * 100
    if pct >= 90: return "A"
    elif pct >= 75: return "B"
    elif pct >= 50: return "C"
    else: return "Fail"

def generate_student_id():
    """Auto-generate a unique student ID."""
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM students")
    count = c.fetchone()[0]
    conn.close()
    return f"STU{(count + 1):05d}"

def attendance_percentage(student_id: str) -> float:
    """Calculate attendance % for a student."""
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM attendance WHERE student_id = ?", (student_id,))
    total = c.fetchone()[0]
    if total == 0:
        conn.close()
        return 0.0
    c.execute("SELECT COUNT(*) FROM attendance WHERE student_id = ? AND status = 'Present'", (student_id,))
    present = c.fetchone()[0]
    conn.close()
    return round((present / total) * 100, 1)

def average_marks_student(student_id: str) -> float:
    """Calculate average % marks for a student."""
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT marks_obtained, total_marks FROM marks WHERE student_id = ?", (student_id,))
    rows = c.fetchall()
    conn.close()
    if not rows:
        return 0.0
    pcts = [(r[0] / r[1]) * 100 for r in rows if r[1] > 0]
    return round(sum(pcts) / len(pcts), 1) if pcts else 0.0

# SESSION STATE INITIALISATION
defaults = {
    "logged_in": False,
    "username": "",
    "role": "",
    "current_page": "dashboard",
    "chat_history": [],
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# LOGIN
def render_login():
    st.markdown("""
    <div style="text-align:center; padding:6vh 0 2rem;">
        <div style="font-size:3.5rem; margin-bottom:0.5rem;">🎓</div>
        <div style="font-family:'Syne',sans-serif; font-size:2.2rem; font-weight:800;
             background:linear-gradient(135deg,#a78bfa,#38bdf8);
             -webkit-background-clip:text; -webkit-text-fill-color:transparent;">
            Smart School Management
        </div>
        <div style="color:#475569; font-size:0.95rem; margin-top:0.4rem;">
            Empowering educators with intelligent tools
        </div>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 1.6, 1])
    with col2:
        with st.container():
            st.markdown("""
            <div style="background:linear-gradient(135deg,#0f0f20,#141430);
                 border:1px solid #252545; border-radius:16px; padding:2rem 1.8rem;">
            """, unsafe_allow_html=True)

            username = st.text_input("👤 Username", placeholder="Enter your username", key="lu")
            password = st.text_input("🔑 Password", type="password", placeholder="Enter your password", key="lp")

            if st.button("🚀 Sign In", use_container_width=True):
                if not username or not password:
                    st.error("Please enter both username and password.")
                else:
                    conn = get_conn()
                    c = conn.cursor()
                    c.execute(
                        "SELECT id, username, role, is_active FROM users WHERE username = ? AND password_hash = ?",
                        (username.strip(), hash_pw(password))
                    )
                    user = c.fetchone()
                    conn.close()
                    if user:
                        if user[3] == 0:
                            st.error("❌ Your account is deactivated. Contact head admin.")
                        else:
                            st.session_state["logged_in"] = True
                            st.session_state["username"] = user[1]
                            st.session_state["role"] = user[2]
                            log_activity(user[1], "LOGIN", f"Role: {user[2]}")
                            st.toast(f"Welcome back, {user[1]}! 👋", icon="🎓")
                            st.rerun()
                    else:
                        st.error("❌ Invalid credentials.")
                        log_activity(username, "FAILED_LOGIN", "")

            st.markdown("</div>", unsafe_allow_html=True)

            st.markdown("""
            <div style="text-align:center; color:#334155; font-size:0.78rem; margin-top:1rem;">
                Contact your Head Admin for account creation
            </div>""", unsafe_allow_html=True)

# SIDEBAR
def render_sidebar():
    with st.sidebar:
        st.markdown(f"""
        <div style="text-align:center; padding:1rem 0 0.5rem;">
            <div style="font-size:2.2rem;">🎓</div>
            <div style="font-family:'Syne',sans-serif; font-weight:800; font-size:1.1rem;
                 background:linear-gradient(135deg,#a78bfa,#38bdf8);
                 -webkit-background-clip:text; -webkit-text-fill-color:transparent;">
                Smart SMS
            </div>
            <div style="color:#64748b; font-size:0.78rem; margin-top:0.2rem;">
                👤 {st.session_state['username']}
                &nbsp;·&nbsp;
                <span style="color:#a78bfa">{st.session_state['role']}</span>
            </div>
        </div>
        <hr style="border-color:#1a1a35; margin:0.8rem 0;">
        """, unsafe_allow_html=True)

        if st.session_state["role"] == "Admin":
            pages = [
                ("🏠", "Dashboard", "dashboard"),
                ("👩‍🎓", "Students", "students"),
                ("👨‍🏫", "Teachers", "teachers"),
                ("📅", "Attendance", "attendance"),
                ("📣", "Announcements", "announcements"),
                ("📈", "Reports", "reports"),
                ("💬", "Chatbot", "chatbot"),
                ("🔔", "Activity Logs", "logs"),
            ]
        else:  # Teacher
            pages = [
                ("🏠", "Dashboard", "dashboard"),
                ("👩‍🎓", "My Students", "students"),
                ("📅", "Attendance", "attendance"),
                ("📊", "Marks", "marks"),
                ("📋", "Assignments", "assignments"),
                ("💬", "Chatbot", "chatbot"),
            ]

        for icon, label, key in pages:
            active = st.session_state["current_page"] == key
            btn_style = "background:linear-gradient(135deg,#5b21b6,#7c3aed);" if active else ""
            if st.button(f"{icon} {label}", key=f"nav_{key}", use_container_width=True):
                st.session_state["current_page"] = key
                st.rerun()

        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🚪 Logout", use_container_width=True, key="logout_btn"):
            log_activity(st.session_state["username"], "LOGOUT", "")
            for k in ["logged_in", "username", "role", "current_page", "chat_history"]:
                st.session_state[k] = defaults[k]
            st.rerun()

        st.markdown("""
        <hr style="border-color:#1a1a35; margin:0.8rem 0;">
        <div style="color:#1e293b; font-size:0.7rem; text-align:center;">
            Smart SMS v1.0 · © 2025
        </div>
        """, unsafe_allow_html=True)

# ─────────────────────────────────────────────
# ── ADMIN DASHBOARD ──
# ─────────────────────────────────────────────
def render_dashboard():
    st.markdown('<div class="page-title">🏠 Dashboard</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="page-sub">Welcome back, <b>{st.session_state["username"]}</b> · {datetime.now().strftime("%A, %d %B %Y")}</div>', unsafe_allow_html=True)

    conn = get_conn()
    total_students = pd.read_sql_query("SELECT COUNT(*) as c FROM students WHERE is_active=1", conn)["c"][0]
    total_teachers = pd.read_sql_query("SELECT COUNT(*) as c FROM users WHERE role='Teacher' AND is_active=1", conn)["c"][0]

    marks_df = pd.read_sql_query("SELECT marks_obtained, total_marks FROM marks", conn)
    avg_marks = 0
    if not marks_df.empty:
        marks_df["pct"] = marks_df["marks_obtained"] / marks_df["total_marks"].replace(0, 1) * 100
        avg_marks = round(marks_df["pct"].mean(), 1)

    att_df = pd.read_sql_query("SELECT status FROM attendance", conn)
    att_pct = 0
    if not att_df.empty:
        att_pct = round((att_df["status"] == "Present").sum() / len(att_df) * 100, 1)

    announcements_count = pd.read_sql_query("SELECT COUNT(*) as c FROM announcements WHERE is_active=1", conn)["c"][0]
    conn.close()

    # KPI Row
    c1, c2, c3, c4, c5 = st.columns(5)
    kpis = [
        (c1, "Total Students", total_students, "enrolled", "#a78bfa"),
        (c2, "Total Teachers", total_teachers, "active", "#38bdf8"),
        (c3, "Average Marks", f"{avg_marks}%", "across all exams", "#4ade80"),
        (c4, "Attendance Rate", f"{att_pct}%", "overall", "#f472b6"),
        (c5, "Announcements", announcements_count, "active", "#f59e0b"),
    ]
    for col, label, val, sub, color in kpis:
        with col:
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label" style="color:{color}">{label}</div>
                <div class="kpi-value">{val}</div>
                <div class="kpi-sub">{sub}</div>
            </div>""", unsafe_allow_html=True)

    st.markdown("---")

    # Charts Row
    col_l, col_r = st.columns(2)
    conn = get_conn()

    with col_l:
        st.markdown("#### 📊 Marks Distribution by Subject")
        marks_data = pd.read_sql_query(
            "SELECT subject, AVG(marks_obtained/NULLIF(total_marks,0)*100) as avg_pct FROM marks GROUP BY subject",
            conn
        )
        if not marks_data.empty:
            fig = px.bar(marks_data, x="subject", y="avg_pct",
                         color="avg_pct",
                         color_continuous_scale=["#ef4444", "#f59e0b", "#4ade80"],
                         labels={"avg_pct": "Avg %", "subject": "Subject"},
                         title="")
            fig.update_layout(
                paper_bgcolor="#0f0f20", plot_bgcolor="#0f0f20",
                font=dict(color="#94a3b8"),
                xaxis=dict(gridcolor="#252545"),
                yaxis=dict(gridcolor="#252545"),
                coloraxis_showscale=False,
                margin=dict(t=10, b=10, l=10, r=10)
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No marks data yet.")

    with col_r:
        st.markdown("#### 📅 Attendance Overview")
        att_data = pd.read_sql_query(
            "SELECT status, COUNT(*) as count FROM attendance GROUP BY status", conn
        )
        if not att_data.empty:
            fig2 = px.pie(att_data, values="count", names="status",
                          color_discrete_sequence=["#4ade80", "#ef4444", "#f59e0b"],
                          hole=0.55)
            fig2.update_layout(
                paper_bgcolor="#0f0f20",
                font=dict(color="#94a3b8"),
                legend=dict(bgcolor="#0f0f20"),
                margin=dict(t=10, b=10)
            )
            st.plotly_chart(fig2, use_container_width=True)
        else:
            st.info("No attendance data yet.")

    # Grade distribution
    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown("#### 🏆 Grade Distribution")
        grade_data = pd.read_sql_query(
            "SELECT grade, COUNT(*) as count FROM marks GROUP BY grade", conn
        )
        if not grade_data.empty:
            fig3 = px.bar(grade_data, x="grade", y="count",
                          color="grade",
                          color_discrete_map={"A": "#4ade80", "B": "#38bdf8", "C": "#f59e0b", "Fail": "#ef4444"},
                          labels={"count": "Students", "grade": "Grade"})
            fig3.update_layout(
                paper_bgcolor="#0f0f20", plot_bgcolor="#0f0f20",
                font=dict(color="#94a3b8"), showlegend=False,
                xaxis=dict(gridcolor="#252545"), yaxis=dict(gridcolor="#252545"),
                margin=dict(t=10, b=10)
            )
            st.plotly_chart(fig3, use_container_width=True)
        else:
            st.info("No grade data yet.")

    with col_b:
        st.markdown("#### 📋 Recent Activity")
        logs_df = pd.read_sql_query(
            "SELECT actor, action, target, timestamp FROM activity_logs ORDER BY timestamp DESC LIMIT 10", conn
        )
        if not logs_df.empty:
            for _, row in logs_df.iterrows():
                st.markdown(f"""
                <div class="log-line">
                    <span style="color:#4ade80">{row['timestamp'][11:]}</span>
                    &nbsp;<b style="color:#e2e8f0">{row['actor']}</b>
                    → <span style="color:#a78bfa">{row['action']}</span>
                    {f"<span style='color:#64748b'> · {row['target']}</span>" if row['target'] else ""}
                </div>""", unsafe_allow_html=True)
        else:
            st.info("No activity logs.")

    conn.close()

    # Announcements ticker
    conn = get_conn()
    ann = pd.read_sql_query(
        "SELECT title, content, created_by, created_at FROM announcements WHERE is_active=1 ORDER BY created_at DESC LIMIT 3",
        conn
    )
    conn.close()
    if not ann.empty:
        st.markdown("---")
        st.markdown("#### 📣 Latest Announcements")
        for _, row in ann.iterrows():
            st.markdown(f"""
            <div class="announcement">
                <h4> {row['title']}</h4>
                <p>{row['content']}</p>
                <small style="color:#475569">By {row['created_by']} · {row['created_at'][:10]}</small>
            </div>""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# ── STUDENT MANAGEMENT ──
# ─────────────────────────────────────────────
def render_students():
    st.markdown('<div class="page-title">👩‍🎓 Student Management</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">Add, edit, delete and search students</div>', unsafe_allow_html=True)

    tab1, tab2, tab3, tab4 = st.tabs(["📋 All Students", "➕ Add Student", "✏️ Edit/Delete", "📥 CSV Upload"])

    # ── Tab 1: View Students ──
    with tab1:
        col1, col2, col3 = st.columns([2, 1, 1])
        with col1:
            search = st.text_input("🔍 Search by name or ID", placeholder="Type to search...", key="stu_search")
        with col2:
            cls_filter = st.selectbox("Class", ["All"] + CLASSES, key="stu_cls")
        with col3:
            sec_filter = st.selectbox("Section", ["All"] + SECTIONS, key="stu_sec")

        with st.spinner("Loading students..."):
            df = fetch_students(cls_filter, sec_filter, search)

        if df.empty:
            st.info("No students found. Add students using the 'Add Student' tab.")
        else:
            st.markdown(f"**{len(df)} student(s) found**")
            # Add computed columns
            df["Att%"] = df["student_id"].apply(attendance_percentage)
            df["Avg%"] = df["student_id"].apply(average_marks_student)

            display_cols = ["student_id", "name", "class", "section", "roll_number",
                            "gender", "guardian_name", "contact", "Att%", "Avg%"]
            available = [c for c in display_cols if c in df.columns or c in ["Att%", "Avg%"]]
            st.dataframe(
                df[available].rename(columns={
                    "student_id": "ID", "name": "Name", "class": "Class",
                    "section": "Section", "roll_number": "Roll", "gender": "Gender",
                    "guardian_name": "Guardian", "contact": "Contact"
                }),
                use_container_width=True,
                hide_index=True
            )

            csv = df.to_csv(index=False)
            st.download_button("📥 Export CSV", data=csv,
                               file_name=f"students_{datetime.now().strftime('%Y%m%d')}.csv",
                               mime="text/csv")

    # ── Tab 2: Add Student ──
    with tab2:
        with st.form("add_student_form", clear_on_submit=True):
            st.markdown("##### 👤 Personal Information")
            c1, c2, c3 = st.columns(3)
            with c1:
                s_name = st.text_input("Full Name *", placeholder="Student full name")
                s_gender = st.selectbox("Gender", ["Male", "Female", "Other"])
            with c2:
                s_class = st.selectbox("Class *", CLASSES)
                s_dob = st.date_input("Date of Birth", min_value=date(2000, 1, 1))
            with c3:
                s_section = st.selectbox("Section *", SECTIONS)
                s_roll = st.number_input("Roll Number", min_value=1, max_value=100, value=1)

            st.markdown("##### 📞 Contact Information")
            c4, c5, c6 = st.columns(3)
            with c4:
                s_guardian = st.text_input("Guardian Name", placeholder="Parent/Guardian")
            with c5:
                s_contact = st.text_input("Contact Number", placeholder="10-digit number")
            with c6:
                s_email = st.text_input("Email", placeholder="student@email.com")

            s_address = st.text_area("Address", placeholder="Full address", height=80)

            submitted = st.form_submit_button("✅ Add Student", use_container_width=True)

        if submitted:
            if not s_name.strip():
                st.error("Student name is required.")
            else:
                try:
                    sid = generate_student_id()
                    conn = get_conn()
                    conn.execute("""
                        INSERT INTO students
                        (student_id, name, class, section, roll_number, gender, dob,
                         guardian_name, contact, email, address, enrollment_date)
                        VALUES (?,?,?,?,?,?,?,?,?,?,?,?)
                    """, (sid, s_name.strip(), s_class, s_section, s_roll,
                          s_gender, str(s_dob), s_guardian.strip(),
                          s_contact.strip(), s_email.strip(), s_address.strip(),
                          datetime.now().strftime("%Y-%m-%d")))
                    conn.commit()
                    conn.close()
                    fetch_students.clear()
                    log_activity(st.session_state["username"], "ADD_STUDENT", f"{sid} - {s_name}")
                    st.success(f"✅ Student '{s_name}' added with ID: **{sid}**")
                    st.toast("Student added!", icon="🎉")
                except Exception as e:
                    st.error(f"Error: {e}")

    # ── Tab 3: Edit / Delete ──
    with tab3:
        st.markdown("##### Search student to edit or delete")
        edit_search = st.text_input("Search by name or ID", key="edit_stu_search")
        if edit_search:
            df = fetch_students(search=edit_search)
            if df.empty:
                st.info("No students found.")
            else:
                for _, row in df.iterrows():
                    with st.expander(f"✏️ {row['name']} — {row['student_id']} ({row['class']}-{row['section']})"):
                        with st.form(f"edit_form_{row['id']}", clear_on_submit=False):
                            ec1, ec2, ec3 = st.columns(3)
                            with ec1:
                                e_name = st.text_input("Name", value=row["name"])
                                e_gender = st.selectbox("Gender", ["Male","Female","Other"],
                                    index=["Male","Female","Other"].index(row["gender"]) if row["gender"] in ["Male","Female","Other"] else 0)
                            with ec2:
                                e_class = st.selectbox("Class", CLASSES,
                                    index=CLASSES.index(row["class"]) if row["class"] in CLASSES else 0)
                                e_roll = st.number_input("Roll", value=int(row["roll_number"] or 1), min_value=1)
                            with ec3:
                                e_section = st.selectbox("Section", SECTIONS,
                                    index=SECTIONS.index(row["section"]) if row["section"] in SECTIONS else 0)
                                e_contact = st.text_input("Contact", value=row["contact"] or "")

                            e_guardian = st.text_input("Guardian", value=row["guardian_name"] or "")
                            e_address = st.text_area("Address", value=row["address"] or "", height=60)

                            col_save, col_del = st.columns(2)
                            with col_save:
                                if st.form_submit_button("💾 Save Changes"):
                                    try:
                                        conn = get_conn()
                                        conn.execute("""
                                            UPDATE students SET name=?, class=?, section=?,
                                            roll_number=?, gender=?, guardian_name=?, contact=?, address=?
                                            WHERE id=?
                                        """, (e_name, e_class, e_section, e_roll, e_gender,
                                              e_guardian, e_contact, e_address, row["id"]))
                                        conn.commit(); conn.close()
                                        fetch_students.clear()
                                        log_activity(st.session_state["username"], "EDIT_STUDENT", row["student_id"])
                                        st.success("Changes saved.")
                                        st.rerun()
                                    except Exception as e:
                                        st.error(str(e))
                            with col_del:
                                if st.form_submit_button("🗑️ Delete Student"):
                                    try:
                                        conn = get_conn()
                                        conn.execute("UPDATE students SET is_active=0 WHERE id=?", (row["id"],))
                                        conn.commit(); conn.close()
                                        fetch_students.clear()
                                        log_activity(st.session_state["username"], "DELETE_STUDENT", row["student_id"])
                                        st.success(f"Student '{row['name']}' removed.")
                                        st.rerun()
                                    except Exception as e:
                                        st.error(str(e))

    # ── Tab 4: CSV Upload ──
    with tab4:
        st.markdown("""
        <div class="alert-info">
        📋 Upload a CSV with columns: <b>name, class, section, roll_number, gender, guardian_name, contact, email, address</b>
        </div>""", unsafe_allow_html=True)

        template_df = pd.DataFrame({
            "name": ["John Doe"], "class": ["Class 5"], "section": ["A"],
            "roll_number": [1], "gender": ["Male"], "guardian_name": ["Jane Doe"],
            "contact": ["9876543210"], "email": ["john@school.com"], "address": ["123 Main St"]
        })
        st.download_button("⬇️ Download Template CSV", data=template_df.to_csv(index=False),
                           file_name="student_template.csv", mime="text/csv")

        uploaded = st.file_uploader("Upload Student CSV", type=["csv"])
        if uploaded:
            try:
                udf = pd.read_csv(uploaded)
                st.markdown(f"**Preview ({len(udf)} rows):**")
                st.dataframe(udf.head(5), use_container_width=True)
                required = ["name", "class", "section"]
                missing = [c for c in required if c not in udf.columns]
                if missing:
                    st.error(f"Missing columns: {missing}")
                elif st.button("📤 Upload All Students"):
                    added, skipped = 0, 0
                    conn = get_conn()
                    for _, r in udf.iterrows():
                        try:
                            sid = generate_student_id()
                            conn.execute("""
                                INSERT INTO students
                                (student_id, name, class, section, roll_number, gender,
                                 guardian_name, contact, email, address, enrollment_date)
                                VALUES (?,?,?,?,?,?,?,?,?,?,?)
                            """, (sid, str(r.get("name","")), str(r.get("class","")),
                                  str(r.get("section","A")), int(r.get("roll_number", 0)),
                                  str(r.get("gender","Male")), str(r.get("guardian_name","")),
                                  str(r.get("contact","")), str(r.get("email","")),
                                  str(r.get("address","")), datetime.now().strftime("%Y-%m-%d")))
                            added += 1
                        except:
                            skipped += 1
                    conn.commit(); conn.close()
                    fetch_students.clear()
                    st.success(f"✅ {added} students added. {skipped} skipped (duplicates/errors).")
            except Exception as e:
                st.error(f"Error reading CSV: {e}")

# ─────────────────────────────────────────────
# ── TEACHERS MANAGEMENT (Admin only) ──
# ─────────────────────────────────────────────
def render_teachers():
    st.markdown('<div class="page-title">👨‍🏫 Teacher Management</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">View and manage teaching staff</div>', unsafe_allow_html=True)

    conn = get_conn()
    teachers_df = pd.read_sql_query(
        "SELECT id, username, role, created_at, is_active FROM users WHERE role='Teacher' ORDER BY username",
        conn
    )
    conn.close()

    if teachers_df.empty:
        st.info("No teachers in the system. Ask the Head Admin to create teacher accounts.")
        return

    search = st.text_input("🔍 Search teachers", placeholder="Search by username...")
    if search:
        teachers_df = teachers_df[teachers_df["username"].str.contains(search, case=False)]

    st.markdown(f"**{len(teachers_df)} teacher(s)**")
    for _, row in teachers_df.iterrows():
        status_badge = '<span class="badge-green">Active</span>' if row["is_active"] else '<span class="badge-red">Inactive</span>'
        st.markdown(f"""
        <div class="student-card">
            <div style="display:flex; align-items:center; justify-content:space-between;">
                <div>
                    <b style="color:#e2e8f0; font-size:1rem;">👤 {row['username']}</b>
                    &nbsp;&nbsp;{status_badge}
                </div>
                <div style="color:#475569; font-size:0.82rem;">
                    Joined: {row['created_at'][:10]}
                </div>
            </div>
        </div>""", unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("##### 📊 Teacher Activity Overview")
    conn = get_conn()
    activity_df = pd.read_sql_query(
        "SELECT actor, COUNT(*) as actions FROM activity_logs WHERE actor IN (SELECT username FROM users WHERE role='Teacher') GROUP BY actor ORDER BY actions DESC",
        conn
    )
    conn.close()
    if not activity_df.empty:
        fig = px.bar(activity_df, x="actor", y="actions",
                     color_discrete_sequence=["#7c3aed"],
                     labels={"actor": "Teacher", "actions": "Actions"})
        fig.update_layout(paper_bgcolor="#0f0f20", plot_bgcolor="#0f0f20",
                          font=dict(color="#94a3b8"),
                          xaxis=dict(gridcolor="#252545"), yaxis=dict(gridcolor="#252545"),
                          margin=dict(t=10))
        st.plotly_chart(fig, use_container_width=True)

# ─────────────────────────────────────────────
# ── ATTENDANCE ──
# ─────────────────────────────────────────────
def render_attendance():
    st.markdown('<div class="page-title">📅 Attendance Management</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">Mark, view and analyse student attendance</div>', unsafe_allow_html=True)

    tab1, tab2, tab3 = st.tabs(["✅ Mark Attendance", "📋 View Attendance", "⚠️ Low Attendance"])

    # ── Mark Attendance ──
    with tab1:
        col1, col2 = st.columns(2)
        with col1:
            att_class = st.selectbox("Class", CLASSES, key="att_cls")
        with col2:
            att_date = st.date_input("Date", value=date.today(), key="att_date")

        students_df = fetch_students(class_filter=att_class)
        if students_df.empty:
            st.info(f"No students found in {att_class}.")
        else:
            st.markdown(f"**Marking attendance for {att_class} — {att_date} ({len(students_df)} students)**")

            # Pre-check existing attendance
            conn = get_conn()
            existing = pd.read_sql_query(
                "SELECT student_id, status FROM attendance WHERE class=? AND date=?",
                conn, params=(att_class, str(att_date))
            )
            conn.close()
            existing_map = dict(zip(existing["student_id"], existing["status"])) if not existing.empty else {}

            attendance_records = {}
            for _, row in students_df.iterrows():
                current = existing_map.get(row["student_id"], "Present")
                c_name, c_status = st.columns([3, 2])
                with c_name:
                    st.markdown(f"<span style='color:#e2e8f0'>👤 {row['name']}</span> <span style='color:#475569'>({row['student_id']})</span>", unsafe_allow_html=True)
                with c_status:
                    status = st.selectbox("Status", ["Present", "Absent", "Late"],
                                          index=["Present","Absent","Late"].index(current),
                                          key=f"att_{row['student_id']}",
                                          label_visibility="collapsed")
                attendance_records[row["student_id"]] = status

            if st.button("💾 Save Attendance", use_container_width=True):
                try:
                    conn = get_conn()
                    for sid, status in attendance_records.items():
                        conn.execute("""
                            INSERT INTO attendance (student_id, date, status, marked_by, class)
                            VALUES (?,?,?,?,?)
                            ON CONFLICT(student_id, date) DO UPDATE SET status=excluded.status
                        """, (sid, str(att_date), status, st.session_state["username"], att_class))
                    conn.commit(); conn.close()
                    fetch_attendance.clear()
                    log_activity(st.session_state["username"], "MARK_ATTENDANCE", f"{att_class} {att_date}")
                    st.success(f"✅ Attendance saved for {att_class} on {att_date}")
                    st.toast("Attendance saved!", icon="📅")
                except Exception as e:
                    st.error(f"Error: {e}")

    # ── View Attendance ──
    with tab2:
        vc1, vc2, vc3 = st.columns(3)
        with vc1:
            v_class = st.selectbox("Class", ["All"] + CLASSES, key="vatt_cls")
        with vc2:
            v_date = st.date_input("Date", value=date.today(), key="vatt_date")
        with vc3:
            v_status = st.selectbox("Status", ["All", "Present", "Absent", "Late"], key="vatt_status")

        att_df = fetch_attendance(class_filter=v_class, date_filter=v_date)
        if v_status != "All":
            att_df = att_df[att_df["status"] == v_status]

        if att_df.empty:
            st.info("No attendance records found.")
        else:
            conn = get_conn()
            stu_names = pd.read_sql_query("SELECT student_id, name FROM students", conn)
            conn.close()
            att_df = att_df.merge(stu_names, on="student_id", how="left")

            def status_style(val):
                colors = {"Present": "#4ade80", "Absent": "#ef4444", "Late": "#f59e0b"}
                return f"color: {colors.get(val, 'white')}"

            st.dataframe(
                att_df[["date", "student_id", "name", "class", "status", "marked_by"]].rename(
                    columns={"student_id": "ID", "name": "Name", "class": "Class",
                             "status": "Status", "marked_by": "Marked By", "date": "Date"}
                ).style.map(status_style, subset=["Status"]),
                use_container_width=True, hide_index=True
            )

            # Attendance trend chart
            st.markdown("#### 📈 Attendance Trend")
            trend = att_df.groupby(["date", "status"]).size().reset_index(name="count")
            if not trend.empty:
                fig = px.line(trend, x="date", y="count", color="status",
                              color_discrete_map={"Present":"#4ade80","Absent":"#ef4444","Late":"#f59e0b"})
                fig.update_layout(paper_bgcolor="#0f0f20", plot_bgcolor="#0f0f20",
                                  font=dict(color="#94a3b8"),
                                  xaxis=dict(gridcolor="#252545"), yaxis=dict(gridcolor="#252545"),
                                  margin=dict(t=10))
                st.plotly_chart(fig, use_container_width=True)

    # ── Low Attendance ──
    with tab3:
        threshold = st.slider("Alert threshold (%)", min_value=50, max_value=85, value=75)
        students_all = fetch_students()
        if students_all.empty:
            st.info("No students yet.")
        else:
            low_att = []
            for _, row in students_all.iterrows():
                pct = attendance_percentage(row["student_id"])
                if pct < threshold:
                    low_att.append({
                        "Student ID": row["student_id"],
                        "Name": row["name"],
                        "Class": row["class"],
                        "Section": row["section"],
                        "Attendance %": pct
                    })
            if not low_att:
                st.markdown(f'<div class="alert-success">✅ All students have attendance above {threshold}%</div>', unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="alert-warn">⚠️ {len(low_att)} students below {threshold}% attendance</div>', unsafe_allow_html=True)
                low_df = pd.DataFrame(low_att).sort_values("Attendance %")
                st.dataframe(low_df, use_container_width=True, hide_index=True)

                fig = px.bar(low_df, x="Name", y="Attendance %",
                             color="Attendance %",
                             color_continuous_scale=["#ef4444", "#f59e0b"],
                             title=f"Students Below {threshold}% Attendance")
                fig.update_layout(paper_bgcolor="#0f0f20", plot_bgcolor="#0f0f20",
                                  font=dict(color="#94a3b8"),
                                  xaxis=dict(gridcolor="#252545"), yaxis=dict(gridcolor="#252545"),
                                  coloraxis_showscale=False, margin=dict(t=30))
                st.plotly_chart(fig, use_container_width=True)

# ─────────────────────────────────────────────
# ── MARKS & RESULTS ──
# ─────────────────────────────────────────────
def render_marks():
    st.markdown('<div class="page-title">📊 Marks & Results</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">Enter marks, auto-grade, and rank students</div>', unsafe_allow_html=True)

    tab1, tab2, tab3, tab4 = st.tabs(["✏️ Enter Marks", "📋 View Results", "🏆 Leaderboard", "📈 Analytics"])

    # ── Enter Marks ──
    with tab1:
        with st.form("marks_form", clear_on_submit=True):
            mc1, mc2 = st.columns(2)
            with mc1:
                m_class = st.selectbox("Class *", CLASSES, key="marks_cls")
                m_subject = st.selectbox("Subject *", SUBJECTS)
            with mc2:
                m_exam = st.selectbox("Exam Type *", EXAM_TYPES)
                m_total = st.number_input("Total Marks *", min_value=1, max_value=500, value=100)

            m_date = st.date_input("Exam Date", value=date.today())

            students_df = fetch_students(class_filter=m_class)
            if students_df.empty:
                st.info(f"No students in {m_class}")
            else:
                st.markdown(f"**Enter marks for {len(students_df)} students:**")
                marks_input = {}
                for _, row in students_df.iterrows():
                    mc_a, mc_b = st.columns([3, 1])
                    with mc_a:
                        st.markdown(f"<span style='color:#e2e8f0'>{row['name']}</span>", unsafe_allow_html=True)
                    with mc_b:
                        obtained = st.number_input("Marks", min_value=0.0, max_value=float(m_total),
                                                   value=0.0, key=f"marks_{row['student_id']}",
                                                   label_visibility="collapsed")
                        marks_input[row["student_id"]] = obtained

            submitted = st.form_submit_button("💾 Save All Marks", use_container_width=True)

        if submitted and not students_df.empty:
            try:
                conn = get_conn()
                for sid, obtained in marks_input.items():
                    grade = calculate_grade(obtained, m_total)
                    conn.execute("""
                        INSERT INTO marks (student_id, subject, exam_type, marks_obtained,
                                          total_marks, grade, entered_by, date, class)
                        VALUES (?,?,?,?,?,?,?,?,?)
                    """, (sid, m_subject, m_exam, obtained, m_total, grade,
                          st.session_state["username"], str(m_date), m_class))
                conn.commit(); conn.close()
                fetch_marks.clear()
                log_activity(st.session_state["username"], "ENTER_MARKS",
                             f"{m_class} {m_subject} {m_exam}")
                st.success(f"✅ Marks saved for {m_subject} ({m_exam})")
                st.toast("Marks saved!", icon="📊")
            except Exception as e:
                st.error(f"Error: {e}")

    # ── View Results ──
    with tab2:
        rc1, rc2, rc3 = st.columns(3)
        with rc1: r_class = st.selectbox("Class", ["All"] + CLASSES, key="res_cls")
        with rc2: r_subject = st.selectbox("Subject", ["All"] + SUBJECTS, key="res_sub")
        with rc3: r_exam = st.selectbox("Exam Type", ["All"] + EXAM_TYPES, key="res_exam")

        conn = get_conn()
        query = "SELECT m.*, s.name FROM marks m LEFT JOIN students s ON m.student_id = s.student_id WHERE 1=1"
        params = []
        if r_class != "All": query += " AND m.class = ?"; params.append(r_class)
        if r_subject != "All": query += " AND m.subject = ?"; params.append(r_subject)
        if r_exam != "All": query += " AND m.exam_type = ?"; params.append(r_exam)
        query += " ORDER BY m.date DESC"
        results_df = pd.read_sql_query(query, conn, params=params)
        conn.close()

        if results_df.empty:
            st.info("No marks data found.")
        else:
            results_df["Percentage"] = (results_df["marks_obtained"] /
                                         results_df["total_marks"].replace(0, 1) * 100).round(1)
            display_df = results_df[["date", "student_id", "name", "class", "subject",
                                     "exam_type", "marks_obtained", "total_marks",
                                     "Percentage", "grade"]].rename(columns={
                "student_id": "ID", "name": "Name", "class": "Class",
                "subject": "Subject", "exam_type": "Exam", "marks_obtained": "Marks",
                "total_marks": "Total", "grade": "Grade", "date": "Date"
            })
            st.dataframe(display_df, use_container_width=True, hide_index=True)

    # ── Leaderboard ──
    with tab3:
        lb_class = st.selectbox("Class", ["All"] + CLASSES, key="lb_cls")
        students_all = fetch_students(class_filter=lb_class if lb_class != "All" else None)
        if students_all.empty:
            st.info("No students found.")
        else:
            leaderboard = []
            for _, row in students_all.iterrows():
                avg = average_marks_student(row["student_id"])
                att = attendance_percentage(row["student_id"])
                leaderboard.append({
                    "Rank": 0,
                    "Name": row["name"],
                    "Class": row["class"],
                    "Section": row["section"],
                    "Avg Marks %": avg,
                    "Attendance %": att,
                    "Grade": "A" if avg >= 90 else "B" if avg >= 75 else "C" if avg >= 50 else "Fail"
                })

            lb_df = pd.DataFrame(leaderboard).sort_values("Avg Marks %", ascending=False)
            lb_df["Rank"] = range(1, len(lb_df) + 1)

            # Medals for top 3
            def rank_label(rank):
                medals = {1: "🥇", 2: "🥈", 3: "🥉"}
                return f"{medals.get(rank, '')} #{rank}"
            lb_df["Rank"] = lb_df["Rank"].apply(rank_label)
            st.dataframe(lb_df, use_container_width=True, hide_index=True)

    # ── Analytics ──
    with tab4:
        an_class = st.selectbox("Class", ["All"] + CLASSES, key="an_cls")
        marks_df = fetch_marks(class_filter=an_class if an_class != "All" else None)
        if marks_df.empty:
            st.info("No marks data for analytics.")
        else:
            marks_df["pct"] = marks_df["marks_obtained"] / marks_df["total_marks"].replace(0, 1) * 100

            acol1, acol2 = st.columns(2)
            with acol1:
                # Subject-wise performance
                subj_perf = marks_df.groupby("subject")["pct"].mean().reset_index()
                fig = px.bar(subj_perf, x="subject", y="pct",
                             color="pct", color_continuous_scale=["#ef4444","#f59e0b","#4ade80"],
                             labels={"pct": "Avg %", "subject": "Subject"},
                             title="Subject-wise Average Performance")
                fig.update_layout(paper_bgcolor="#0f0f20", plot_bgcolor="#0f0f20",
                                  font=dict(color="#94a3b8"), coloraxis_showscale=False,
                                  xaxis=dict(gridcolor="#252545"), yaxis=dict(gridcolor="#252545"),
                                  margin=dict(t=40))
                st.plotly_chart(fig, use_container_width=True)

            with acol2:
                # Exam type comparison
                exam_perf = marks_df.groupby("exam_type")["pct"].mean().reset_index()
                fig2 = px.pie(exam_perf, names="exam_type", values="pct",
                              color_discrete_sequence=px.colors.sequential.Purpor,
                              hole=0.45, title="Performance by Exam Type")
                fig2.update_layout(paper_bgcolor="#0f0f20", font=dict(color="#94a3b8"),
                                   legend=dict(bgcolor="#0f0f20"), margin=dict(t=40))
                st.plotly_chart(fig2, use_container_width=True)

            # Grade distribution over time
            grade_trend = marks_df.groupby(["date", "grade"]).size().reset_index(name="count")
            if not grade_trend.empty:
                fig3 = px.line(grade_trend, x="date", y="count", color="grade",
                               color_discrete_map={"A":"#4ade80","B":"#38bdf8","C":"#f59e0b","Fail":"#ef4444"},
                               title="Grade Distribution Over Time")
                fig3.update_layout(paper_bgcolor="#0f0f20", plot_bgcolor="#0f0f20",
                                   font=dict(color="#94a3b8"),
                                   xaxis=dict(gridcolor="#252545"), yaxis=dict(gridcolor="#252545"),
                                   margin=dict(t=40))
                st.plotly_chart(fig3, use_container_width=True)

# ─────────────────────────────────────────────
# ── ASSIGNMENTS ──
# ─────────────────────────────────────────────
def render_assignments():
    st.markdown('<div class="page-title">📋 Assignments</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">Create, manage and track assignments</div>', unsafe_allow_html=True)

    tab1, tab2 = st.tabs(["➕ Create Assignment", "📋 View Assignments"])

    with tab1:
        with st.form("assignment_form", clear_on_submit=True):
            asc1, asc2 = st.columns(2)
            with asc1:
                a_title = st.text_input("Assignment Title *", placeholder="e.g. Chapter 3 Exercise")
                a_class = st.selectbox("Class *", CLASSES)
            with asc2:
                a_subject = st.selectbox("Subject *", SUBJECTS)
                a_deadline = st.date_input("Deadline *", min_value=date.today())
            a_desc = st.text_area("Description", placeholder="Assignment details, instructions...", height=100)
            submitted = st.form_submit_button("✅ Create Assignment", use_container_width=True)

        if submitted:
            if not a_title.strip():
                st.error("Title is required.")
            else:
                try:
                    conn = get_conn()
                    conn.execute("""
                        INSERT INTO assignments (title, description, class, subject, deadline, created_by, created_at)
                        VALUES (?,?,?,?,?,?,?)
                    """, (a_title.strip(), a_desc.strip(), a_class, a_subject,
                          str(a_deadline), st.session_state["username"],
                          datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
                    conn.commit(); conn.close()
                    log_activity(st.session_state["username"], "CREATE_ASSIGNMENT", a_title)
                    st.success(f"✅ Assignment '{a_title}' created!")
                    st.toast("Assignment created!", icon="📋")
                except Exception as e:
                    st.error(str(e))

    with tab2:
        fc1, fc2 = st.columns(2)
        with fc1:
            f_class = st.selectbox("Filter by Class", ["All"] + CLASSES, key="asn_cls")
        with fc2:
            f_subj = st.selectbox("Filter by Subject", ["All"] + SUBJECTS, key="asn_sub")

        conn = get_conn()
        query = "SELECT * FROM assignments WHERE 1=1"
        params = []
        if f_class != "All": query += " AND class = ?"; params.append(f_class)
        if f_subj != "All": query += " AND subject = ?"; params.append(f_subj)
        query += " ORDER BY deadline ASC"
        asn_df = pd.read_sql_query(query, conn, params=params)
        conn.close()

        if asn_df.empty:
            st.info("No assignments found.")
        else:
            today = date.today()
            for _, row in asn_df.iterrows():
                try:
                    deadline_dt = datetime.strptime(row["deadline"], "%Y-%m-%d").date()
                    days_left = (deadline_dt - today).days
                    if days_left < 0:
                        dl_badge = f'<span class="badge-red">Expired</span>'
                    elif days_left <= 2:
                        dl_badge = f'<span class="badge-yellow">Due in {days_left}d</span>'
                    else:
                        dl_badge = f'<span class="badge-green">Due in {days_left}d</span>'
                except:
                    dl_badge = ""

                with st.expander(f"📋 {row['title']} — {row['class']} · {row['subject']}"):
                    st.markdown(f"""
                    <div style="display:flex; gap:1rem; flex-wrap:wrap; margin-bottom:0.7rem;">
                        <span class="badge-purple">{row['class']}</span>
                        <span class="badge-blue">{row['subject']}</span>
                        {dl_badge}
                        <span style="color:#475569; font-size:0.82rem;">By: {row['created_by']}</span>
                    </div>
                    <p style="color:#94a3b8; margin:0;">{row['description'] or 'No description provided.'}</p>
                    <div style="color:#475569; font-size:0.78rem; margin-top:0.5rem;">
                        Deadline: {row['deadline']} · Created: {row['created_at'][:10]}
                    </div>
                    """, unsafe_allow_html=True)

                    if st.session_state["role"] == "Admin" or row["created_by"] == st.session_state["username"]:
                        if st.button(f"🗑️ Delete", key=f"del_asn_{row['id']}"):
                            conn = get_conn()
                            conn.execute("DELETE FROM assignments WHERE id=?", (row["id"],))
                            conn.commit(); conn.close()
                            st.toast("Assignment deleted")
                            st.rerun()

# ─────────────────────────────────────────────
# ── ANNOUNCEMENTS ──
# ─────────────────────────────────────────────
def render_announcements():
    st.markdown('<div class="page-title">📣 Announcements</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">School notices and updates</div>', unsafe_allow_html=True)

    tab1, tab2 = st.tabs(["📋 View Notices", "➕ Add Notice"])

    with tab1:
        conn = get_conn()
        ann_df = pd.read_sql_query(
            "SELECT * FROM announcements WHERE is_active=1 ORDER BY created_at DESC", conn
        )
        conn.close()

        if ann_df.empty:
            st.info("No announcements at this time.")
        else:
            for _, row in ann_df.iterrows():
                st.markdown(f"""
                <div class="announcement">
                    <h4> {row['title']}</h4>
                    <p>{row['content']}</p>
                    <small style="color:#475569">
                        Posted by <b>{row['created_by']}</b> · {row['created_at'][:10]}
                    </small>
                </div>""", unsafe_allow_html=True)
                if st.session_state["role"] == "Admin":
                    if st.button(f"🗑️ Remove", key=f"del_ann_{row['id']}"):
                        conn = get_conn()
                        conn.execute("UPDATE announcements SET is_active=0 WHERE id=?", (row["id"],))
                        conn.commit(); conn.close()
                        st.rerun()

    with tab2:
        if st.session_state["role"] not in ["Admin"]:
            st.info("Only Admin users can post announcements.")
            return
        with st.form("ann_form", clear_on_submit=True):
            ann_title = st.text_input("Title *", placeholder="Announcement title")
            ann_content = st.text_area("Content *", placeholder="Announcement body...", height=120)
            submitted = st.form_submit_button("📣 Post Announcement", use_container_width=True)
        if submitted:
            if not ann_title.strip() or not ann_content.strip():
                st.error("Both title and content are required.")
            else:
                conn = get_conn()
                conn.execute("""
                    INSERT INTO announcements (title, content, created_by, created_at)
                    VALUES (?,?,?,?)
                """, (ann_title.strip(), ann_content.strip(),
                      st.session_state["username"],
                      datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
                conn.commit(); conn.close()
                log_activity(st.session_state["username"], "POST_ANNOUNCEMENT", ann_title)
                st.success("✅ Announcement posted!")
                st.rerun()

# ─────────────────────────────────────────────
# ── REPORTS & PDF ──
# ─────────────────────────────────────────────
def render_reports():
    st.markdown('<div class="page-title">📈 Reports & Exports</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">Generate and download student reports and PDFs</div>', unsafe_allow_html=True)

    tab1, tab2, tab3 = st.tabs(["📄 Student Report Card", "📊 Class Report", "📥 Data Export"])

    # ── Individual Report Card ──
    with tab1:
        rc_search = st.text_input("🔍 Find student", placeholder="Name or Student ID...")
        if rc_search:
            matches = fetch_students(search=rc_search)
            if matches.empty:
                st.info("No student found.")
            else:
                options = {row["student_id"]: f"{row['name']} ({row['student_id']})" for _, row in matches.iterrows()}
                selected_id = st.selectbox("Select Student", list(options.keys()),
                                           format_func=lambda x: options[x])
                student_row = matches[matches["student_id"] == selected_id].iloc[0]

                # Compute stats
                att_pct = attendance_percentage(selected_id)
                avg_marks = average_marks_student(selected_id)
                overall_grade = "A" if avg_marks >= 90 else "B" if avg_marks >= 75 else "C" if avg_marks >= 50 else "Fail"

                conn = get_conn()
                marks_detail = pd.read_sql_query(
                    "SELECT subject, exam_type, marks_obtained, total_marks, grade, date FROM marks WHERE student_id=? ORDER BY date",
                    conn, params=(selected_id,)
                )
                conn.close()

                # Display report card
                st.markdown(f"""
                <div style="background:linear-gradient(135deg,#0f0f20,#141430);
                     border:1px solid #252545; border-radius:16px; padding:1.5rem 2rem; margin-bottom:1rem;">
                    <div style="display:flex; justify-content:space-between; align-items:flex-start;">
                        <div>
                            <div style="font-family:'Syne',sans-serif; font-size:1.5rem; font-weight:800; color:#f8fafc;">
                                {student_row['name']}
                            </div>
                            <div style="color:#475569; font-size:0.88rem; margin-top:0.2rem;">
                                {student_row['student_id']} · {student_row['class']}-{student_row['section']}
                            </div>
                        </div>
                        <div style="text-align:right;">
                            <div style="font-size:2.5rem; font-weight:800; font-family:'Syne',sans-serif;
                                 color:{'#4ade80' if overall_grade=='A' else '#38bdf8' if overall_grade=='B' else '#f59e0b' if overall_grade=='C' else '#ef4444'}">
                                {overall_grade}
                            </div>
                            <div style="color:#475569; font-size:0.78rem;">Overall Grade</div>
                        </div>
                    </div>
                    <div style="display:flex; gap:2rem; margin-top:1rem;">
                        <div><div style="color:#a78bfa; font-size:0.75rem;">AVG MARKS</div>
                             <div style="color:#f8fafc; font-size:1.4rem; font-weight:700;">{avg_marks}%</div></div>
                        <div><div style="color:#38bdf8; font-size:0.75rem;">ATTENDANCE</div>
                             <div style="color:#f8fafc; font-size:1.4rem; font-weight:700;">{att_pct}%</div></div>
                        <div><div style="color:#4ade80; font-size:0.75rem;">GUARDIAN</div>
                             <div style="color:#f8fafc; font-size:1rem;">{student_row['guardian_name'] or 'N/A'}</div></div>
                        <div><div style="color:#f472b6; font-size:0.75rem;">CONTACT</div>
                             <div style="color:#f8fafc; font-size:1rem;">{student_row['contact'] or 'N/A'}</div></div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

                if not marks_detail.empty:
                    marks_detail["Percentage"] = (marks_detail["marks_obtained"] /
                                                   marks_detail["total_marks"].replace(0,1) * 100).round(1)
                    st.dataframe(marks_detail, use_container_width=True, hide_index=True)

                    # Chart
                    fig = px.bar(marks_detail, x="subject", y="Percentage",
                                 color="grade",
                                 color_discrete_map={"A":"#4ade80","B":"#38bdf8","C":"#f59e0b","Fail":"#ef4444"},
                                 labels={"Percentage": "%", "subject": "Subject"})
                    fig.update_layout(paper_bgcolor="#0f0f20", plot_bgcolor="#0f0f20",
                                      font=dict(color="#94a3b8"),
                                      xaxis=dict(gridcolor="#252545"), yaxis=dict(gridcolor="#252545"),
                                      margin=dict(t=10))
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("No marks recorded for this student.")

                # PDF Generation
                if FPDF_AVAILABLE:
                    if st.button("📄 Generate PDF Report Card", use_container_width=True):
                        with st.spinner("Generating PDF..."):
                            try:
                                pdf = FPDF()
                                pdf.add_page()
                                pdf.set_margins(20, 20, 20)

                                # Header
                                pdf.set_fill_color(15, 15, 32)
                                pdf.rect(0, 0, 210, 40, "F")
                                pdf.set_font("Helvetica", "B", 20)
                                pdf.set_text_color(167, 139, 250)
                                pdf.cell(0, 15, "SMART SCHOOL MANAGEMENT", align="C", ln=True)
                                pdf.set_font("Helvetica", "", 11)
                                pdf.set_text_color(148, 163, 184)
                                pdf.cell(0, 8, "Student Report Card", align="C", ln=True)

                                pdf.ln(10)
                                pdf.set_text_color(30, 30, 50)

                                # Student info
                                pdf.set_font("Helvetica", "B", 14)
                                pdf.set_text_color(50, 50, 80)
                                pdf.cell(0, 10, f"Student: {student_row['name']}", ln=True)
                                pdf.set_font("Helvetica", "", 11)
                                pdf.cell(0, 8, f"ID: {selected_id}  |  Class: {student_row['class']}-{student_row['section']}", ln=True)
                                pdf.cell(0, 8, f"Guardian: {student_row['guardian_name'] or 'N/A'}  |  Contact: {student_row['contact'] or 'N/A'}", ln=True)
                                pdf.ln(5)

                                # Summary
                                pdf.set_font("Helvetica", "B", 12)
                                pdf.cell(0, 8, f"Overall Grade: {overall_grade}  |  Avg Marks: {avg_marks}%  |  Attendance: {att_pct}%", ln=True)
                                pdf.ln(5)

                                # Marks table
                                if not marks_detail.empty:
                                    pdf.set_font("Helvetica", "B", 11)
                                    pdf.set_fill_color(230, 220, 255)
                                    for col_name, width in [("Subject",50),("Exam",40),("Marks",25),("Total",25),("Grade",20),("Date",30)]:
                                        pdf.cell(width, 9, col_name, border=1, fill=True)
                                    pdf.ln()
                                    pdf.set_font("Helvetica", "", 10)
                                    for _, mrow in marks_detail.iterrows():
                                        pdf.cell(50, 8, str(mrow["subject"])[:20], border=1)
                                        pdf.cell(40, 8, str(mrow["exam_type"])[:15], border=1)
                                        pdf.cell(25, 8, str(mrow["marks_obtained"]), border=1)
                                        pdf.cell(25, 8, str(mrow["total_marks"]), border=1)
                                        pdf.cell(20, 8, str(mrow["grade"]), border=1)
                                        pdf.cell(30, 8, str(mrow["date"])[:10], border=1)
                                        pdf.ln()

                                pdf.ln(8)
                                pdf.set_font("Helvetica", "I", 9)
                                pdf.set_text_color(150, 150, 180)
                                pdf.cell(0, 6, f"Generated on: {datetime.now().strftime('%d %B %Y %H:%M')} | Smart SMS", ln=True)

                                pdf_bytes = pdf.output(dest="S").encode("latin-1")
                                st.download_button(
                                    label="⬇️ Download PDF Report Card",
                                    data=pdf_bytes,
                                    file_name=f"report_{selected_id}_{datetime.now().strftime('%Y%m%d')}.pdf",
                                    mime="application/pdf"
                                )
                            except Exception as e:
                                st.error(f"PDF error: {e}")
                else:
                    st.warning("Install `fpdf2` to enable PDF generation: `pip install fpdf2`")

    # ── Class Report ──
    with tab2:
        cr_class = st.selectbox("Select Class", CLASSES, key="cr_cls")
        students_df = fetch_students(class_filter=cr_class)
        if students_df.empty:
            st.info(f"No students in {cr_class}")
        else:
            report_data = []
            for _, row in students_df.iterrows():
                report_data.append({
                    "Student ID": row["student_id"],
                    "Name": row["name"],
                    "Section": row["section"],
                    "Avg Marks %": average_marks_student(row["student_id"]),
                    "Attendance %": attendance_percentage(row["student_id"]),
                    "Grade": "A" if average_marks_student(row["student_id"]) >= 90 else
                             "B" if average_marks_student(row["student_id"]) >= 75 else
                             "C" if average_marks_student(row["student_id"]) >= 50 else "Fail"
                })
            report_df = pd.DataFrame(report_data).sort_values("Avg Marks %", ascending=False)
            st.dataframe(report_df, use_container_width=True, hide_index=True)

            csv = report_df.to_csv(index=False)
            st.download_button(f"📥 Export {cr_class} Report", data=csv,
                               file_name=f"{cr_class.replace(' ','_')}_report.csv", mime="text/csv")

            fig = px.scatter(report_df, x="Attendance %", y="Avg Marks %",
                             color="Grade", size_max=20, text="Name",
                             color_discrete_map={"A":"#4ade80","B":"#38bdf8","C":"#f59e0b","Fail":"#ef4444"},
                             title=f"{cr_class} — Marks vs Attendance")
            fig.update_layout(paper_bgcolor="#0f0f20", plot_bgcolor="#0f0f20",
                              font=dict(color="#94a3b8"),
                              xaxis=dict(gridcolor="#252545"), yaxis=dict(gridcolor="#252545"),
                              margin=dict(t=40))
            st.plotly_chart(fig, use_container_width=True)

    # ── Data Export ──
    with tab3:
        st.markdown("#### 📦 Export All Data")
        conn = get_conn()
        tables = {
            "Students": "SELECT * FROM students WHERE is_active=1",
            "Attendance": "SELECT * FROM attendance",
            "Marks": "SELECT * FROM marks",
            "Assignments": "SELECT * FROM assignments",
            "Announcements": "SELECT * FROM announcements",
        }
        for table_name, query in tables.items():
            df = pd.read_sql_query(query, conn)
            if not df.empty:
                col_a, col_b = st.columns([3, 1])
                with col_a:
                    st.markdown(f"**{table_name}** — {len(df)} records")
                with col_b:
                    st.download_button(
                        f"⬇️ {table_name}",
                        data=df.to_csv(index=False),
                        file_name=f"{table_name.lower()}_{datetime.now().strftime('%Y%m%d')}.csv",
                        mime="text/csv",
                        key=f"export_{table_name}"
                    )
        conn.close()

# ─────────────────────────────────────────────
# ── AI INSIGHTS ──
# ─────────────────────────────────────────────
def render_ai():
    st.markdown('<div class="page-title">🤖 AI Insights</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">Machine learning predictions for student performance</div>', unsafe_allow_html=True)

    if not ML_AVAILABLE:
        st.warning("Install scikit-learn and numpy: `pip install scikit-learn numpy`")
        return

    tab1, tab2 = st.tabs(["⚡ Risk Prediction", "📊 Performance Insights"])

    with tab1:
        st.markdown("""
        <div class="alert-info">
        🤖 The AI model uses marks and attendance data to predict which students are <b>At Risk</b> or <b>Safe</b>.
        </div>""", unsafe_allow_html=True)

        students_df = fetch_students()
        if len(students_df) < 3:
            st.warning("Need at least 3 students with marks and attendance data for AI predictions.")
            return

        # Build feature matrix
        features = []
        labels = []
        for _, row in students_df.iterrows():
            avg_m = average_marks_student(row["student_id"])
            att_p = attendance_percentage(row["student_id"])
            if avg_m == 0 and att_p == 0:
                continue
            features.append([avg_m, att_p])
            label = "At Risk" if avg_m < 50 or att_p < 75 else "Safe"
            labels.append(label)

        if len(features) < 3:
            st.warning("Not enough data with marks/attendance for predictions.")
            return

        X = np.array(features)
        y = np.array(labels)

        try:
            le = LabelEncoder()
            y_enc = le.fit_transform(y)
            model = RandomForestClassifier(n_estimators=50, random_state=42)
            model.fit(X, y_enc)

            predictions = le.inverse_transform(model.predict(X))
            probas = model.predict_proba(X)

            pred_data = []
            for i, (_, row) in enumerate(students_df[students_df.apply(
                lambda r: not (average_marks_student(r["student_id"]) == 0 and
                               attendance_percentage(r["student_id"]) == 0), axis=1
            )].iterrows()):
                if i >= len(predictions):
                    break
                pred_data.append({
                    "Student": row["name"],
                    "Class": row["class"],
                    "Avg Marks %": features[i][0],
                    "Attendance %": features[i][1],
                    "Prediction": predictions[i],
                    "Confidence": f"{max(probas[i]) * 100:.1f}%"
                })

            pred_df = pd.DataFrame(pred_data)
            at_risk = pred_df[pred_df["Prediction"] == "At Risk"]
            safe = pred_df[pred_df["Prediction"] == "Safe"]

            c1, c2 = st.columns(2)
            with c1:
                st.markdown(f"""
                <div class="kpi-card">
                    <div class="kpi-label" style="color:#ef4444">At Risk Students</div>
                    <div class="kpi-value">{len(at_risk)}</div>
                    <div class="kpi-sub">Need immediate attention</div>
                </div>""", unsafe_allow_html=True)
            with c2:
                st.markdown(f"""
                <div class="kpi-card">
                    <div class="kpi-label" style="color:#4ade80">Safe Students</div>
                    <div class="kpi-value">{len(safe)}</div>
                    <div class="kpi-sub">Performing well</div>
                </div>""", unsafe_allow_html=True)

            st.markdown("#### 📋 Prediction Results")
            def color_pred(val):
                return "color: #ef4444" if val == "At Risk" else "color: #4ade80"
            st.dataframe(
                pred_df.style.map(color_pred, subset=["Prediction"]),
                use_container_width=True, hide_index=True
            )

            # Scatter plot
            if not pred_df.empty:
                fig = px.scatter(pred_df, x="Attendance %", y="Avg Marks %",
                                 color="Prediction", text="Student",
                                 color_discrete_map={"At Risk": "#ef4444", "Safe": "#4ade80"},
                                 size_max=15, title="AI Prediction Map")
                fig.add_hline(y=50, line_dash="dash", line_color="#f59e0b",
                              annotation_text="Marks threshold (50%)")
                fig.add_vline(x=75, line_dash="dash", line_color="#38bdf8",
                              annotation_text="Attendance threshold (75%)")
                fig.update_layout(paper_bgcolor="#0f0f20", plot_bgcolor="#0f0f20",
                                  font=dict(color="#94a3b8"),
                                  xaxis=dict(gridcolor="#252545"), yaxis=dict(gridcolor="#252545"),
                                  margin=dict(t=40))
                st.plotly_chart(fig, use_container_width=True)

        except Exception as e:
            st.error(f"ML error: {e}")

    with tab2:
        st.markdown("#### 🔍 Weak Students (Below 50% average)")
        students_df = fetch_students()
        weak = []
        for _, row in students_df.iterrows():
            avg = average_marks_student(row["student_id"])
            if avg < 50:
                weak.append({"Name": row["name"], "Class": row["class"],
                             "Avg %": avg, "Attendance %": attendance_percentage(row["student_id"])})
        if weak:
            st.dataframe(pd.DataFrame(weak).sort_values("Avg %"), use_container_width=True, hide_index=True)
        else:
            st.success("✅ No students below 50% average marks!")

        st.markdown("#### 🏆 Top Performers (Above 90%)")
        toppers = []
        for _, row in students_df.iterrows():
            avg = average_marks_student(row["student_id"])
            if avg >= 90:
                toppers.append({"Name": row["name"], "Class": row["class"],
                                "Avg %": avg, "Attendance %": attendance_percentage(row["student_id"])})
        if toppers:
            st.dataframe(pd.DataFrame(toppers).sort_values("Avg %", ascending=False),
                         use_container_width=True, hide_index=True)
        else:
            st.info("No students above 90% yet.")

# ─────────────────────────────────────────────
# ── CHATBOT ──
# ─────────────────────────────────────────────
def process_chatbot_query(query: str) -> str:
    """Process natural language chatbot queries and return responses."""
    q = query.lower().strip()
    conn = get_conn()

    try:
        # Show students
        if any(k in q for k in ["show students", "list students", "all students", "students"]):
            df = pd.read_sql_query("SELECT name, class, section FROM students WHERE is_active=1 LIMIT 10", conn)
            if df.empty:
                return "📭 No students in the database yet."
            names = ", ".join(df["name"].tolist())
            return f"📋 **{len(df)} students** (showing up to 10):\n\n{names}\n\nUse the Students page to see all."

        # Average marks
        elif any(k in q for k in ["average marks", "avg marks", "mean marks", "average score"]):
            result = pd.read_sql_query(
                "SELECT AVG(marks_obtained * 100.0 / NULLIF(total_marks,0)) as avg FROM marks", conn
            )
            avg = result["avg"][0]
            if avg is None:
                return "📊 No marks data available yet."
            return f"📊 The overall **average marks** across all students and subjects is **{avg:.1f}%**."

        # Low attendance
        elif any(k in q for k in ["low attendance", "absent", "poor attendance", "attendance below"]):
            att_df = pd.read_sql_query("""
                SELECT s.name, s.class,
                       ROUND(100.0 * SUM(CASE WHEN a.status='Present' THEN 1 ELSE 0 END) / COUNT(*), 1) as pct
                FROM attendance a
                JOIN students s ON a.student_id = s.student_id
                GROUP BY a.student_id
                HAVING pct < 75
                ORDER BY pct ASC
                LIMIT 5
            """, conn)
            if att_df.empty:
                return "✅ Great news! No students have attendance below 75%."
            rows = "\n".join([f"• **{r['name']}** ({r['class']}): {r['pct']}%" for _, r in att_df.iterrows()])
            return f"⚠️ Students with **attendance below 75%**:\n\n{rows}"

        # Total students
        elif any(k in q for k in ["how many students", "total students", "student count", "number of students"]):
            count = pd.read_sql_query("SELECT COUNT(*) as c FROM students WHERE is_active=1", conn)["c"][0]
            return f"👩‍🎓 There are **{count} active students** in the system."

        # Total teachers
        elif any(k in q for k in ["how many teachers", "total teachers", "teacher count"]):
            count = pd.read_sql_query("SELECT COUNT(*) as c FROM users WHERE role='Teacher' AND is_active=1", conn)["c"][0]
            return f"👨‍🏫 There are **{count} active teachers** in the system."

        # Top student
        elif any(k in q for k in ["top student", "topper", "best student", "highest marks"]):
            result = pd.read_sql_query("""
                SELECT s.name, s.class,
                       ROUND(AVG(m.marks_obtained * 100.0 / NULLIF(m.total_marks,0)), 1) as avg_pct
                FROM marks m
                JOIN students s ON m.student_id = s.student_id
                GROUP BY m.student_id
                ORDER BY avg_pct DESC
                LIMIT 1
            """, conn)
            if result.empty:
                return "No marks data to find top student."
            row = result.iloc[0]
            return f"🏆 The **top student** is **{row['name']}** ({row['class']}) with an average of **{row['avg_pct']}%**!"

        # Attendance percentage
        elif any(k in q for k in ["attendance percentage", "attendance rate", "overall attendance"]):
            result = pd.read_sql_query(
                "SELECT ROUND(100.0 * SUM(CASE WHEN status='Present' THEN 1 ELSE 0 END) / COUNT(*), 1) as pct FROM attendance",
                conn
            )
            pct = result["pct"][0]
            if pct is None:
                return "No attendance data recorded yet."
            return f"📅 The overall **attendance rate** is **{pct}%**."

        # Failing students
        elif any(k in q for k in ["failing", "fail", "at risk", "danger"]):
            result = pd.read_sql_query("""
                SELECT s.name, s.class,
                       ROUND(AVG(m.marks_obtained * 100.0 / NULLIF(m.total_marks,0)), 1) as avg_pct
                FROM marks m
                JOIN students s ON m.student_id = s.student_id
                GROUP BY m.student_id
                HAVING avg_pct < 50
                ORDER BY avg_pct ASC
                LIMIT 5
            """, conn)
            if result.empty:
                return "✅ No students currently failing (below 50% average)."
            rows = "\n".join([f"• **{r['name']}** ({r['class']}): {r['avg_pct']}%" for _, r in result.iterrows()])
            return f"❗ Students with **below 50% average**:\n\n{rows}"

        # Announcements
        elif any(k in q for k in ["announcement", "notice", "news"]):
            ann = pd.read_sql_query(
                "SELECT title, content FROM announcements WHERE is_active=1 ORDER BY created_at DESC LIMIT 3", conn
            )
            if ann.empty:
                return "📣 No active announcements."
            rows = "\n\n".join([f"**{r['title']}**: {r['content'][:100]}..." for _, r in ann.iterrows()])
            return f"📣 **Latest Announcements:**\n\n{rows}"

        # Help
        elif any(k in q for k in ["help", "what can you", "commands", "queries"]):
            return """💬 I can help with:

• **"show students"** — List students
• **"total students"** / **"total teachers"**
• **"average marks"** — Overall avg performance
• **"low attendance"** — Students below 75%
• **"top student"** / **"topper"**
• **"failing students"** — Below 50% avg
• **"attendance percentage"** — Overall rate
• **"announcements"** — Latest notices

Just type a question naturally!"""

        else:
            return f"🤔 I'm not sure about '{query}'. Try asking about students, marks, attendance, or type **'help'** for all commands."

    except Exception as e:
        return f"⚠️ Error processing query: {str(e)}"
    finally:
        conn.close()

def render_chatbot():
    st.markdown('<div class="page-title">💬 School Chatbot</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">Ask questions about students, marks, attendance and more</div>', unsafe_allow_html=True)

    # Suggested queries
    st.markdown("**Quick queries:**")
    qcols = st.columns(4)
    quick = ["show students", "average marks", "low attendance", "top student"]
    for i, q in enumerate(quick):
        with qcols[i]:
            if st.button(f"💡 {q}", key=f"quick_{i}"):
                response = process_chatbot_query(q)
                st.session_state["chat_history"].append({"role": "user", "content": q})
                st.session_state["chat_history"].append({"role": "bot", "content": response})
                st.rerun()

    st.markdown("---")

    # Chat history
    chat_container = st.container()
    with chat_container:
        if not st.session_state["chat_history"]:
            st.markdown("""
            <div style="text-align:center; padding:3rem; color:#334155;">
                <div style="font-size:3rem; margin-bottom:1rem;">🤖</div>
                <div style="font-size:1.1rem; color:#475569;">Ask me anything about your school!</div>
                <div style="font-size:0.85rem; margin-top:0.5rem; color:#334155;">Try: "show students" or "average marks"</div>
            </div>""", unsafe_allow_html=True)
        else:
            for msg in st.session_state["chat_history"]:
                if msg["role"] == "user":
                    st.markdown(f"""
                    <div class="chat-user">
                        <b style="color:#a78bfa">You:</b><br>
                        <span style="color:#e2e8f0">{msg['content']}</span>
                    </div>""", unsafe_allow_html=True)
                else:
                    st.markdown(f"""
                    <div class="chat-bot">
                        <b style="color:#38bdf8">🤖 Assistant:</b><br>
                        <span style="color:#cbd5e1">{msg['content']}</span>
                    </div>""", unsafe_allow_html=True)

    # Input
    st.markdown("---")
    col_input, col_send = st.columns([5, 1])
    with col_input:
        user_input = st.text_input("Query", placeholder="Type your query...",
                                   key="chat_input", label_visibility="collapsed")
    with col_send:
        send = st.button("Send 🚀", use_container_width=True)

    if send and user_input.strip():
        response = process_chatbot_query(user_input.strip())
        st.session_state["chat_history"].append({"role": "user", "content": user_input.strip()})
        st.session_state["chat_history"].append({"role": "bot", "content": response})
        st.rerun()

    if st.session_state["chat_history"]:
        if st.button("🗑️ Clear Chat"):
            st.session_state["chat_history"] = []
            st.rerun()

# ─────────────────────────────────────────────
# ── ACTIVITY LOGS ──
# ─────────────────────────────────────────────
def render_logs():
    st.markdown('<div class="page-title">🔔 Activity Logs</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">Track all system actions and changes</div>', unsafe_allow_html=True)

    conn = get_conn()
    limit = st.selectbox("Show last", [50, 100, 200], index=1)
    logs_df = pd.read_sql_query(
        "SELECT * FROM activity_logs ORDER BY timestamp DESC LIMIT ?", conn, params=(limit,)
    )
    conn.close()

    search = st.text_input("🔍 Filter logs", placeholder="Search by actor, action, target...")
    if search and not logs_df.empty:
        mask = (
            logs_df["actor"].str.contains(search, case=False, na=False) |
            logs_df["action"].str.contains(search, case=False, na=False) |
            logs_df["target"].astype(str).str.contains(search, case=False, na=False)
        )
        logs_df = logs_df[mask]

    if logs_df.empty:
        st.info("No logs found.")
    else:
        st.markdown(f"**{len(logs_df)} log entries**")
        for _, row in logs_df.iterrows():
            action_colors = {
                "LOGIN": "#4ade80", "LOGOUT": "#94a3b8",
                "ADD_STUDENT": "#38bdf8", "EDIT_STUDENT": "#f59e0b",
                "DELETE_STUDENT": "#ef4444", "MARK_ATTENDANCE": "#a78bfa",
                "ENTER_MARKS": "#818cf8", "CREATE_ASSIGNMENT": "#fb923c",
                "POST_ANNOUNCEMENT": "#f472b6",
            }
            color = action_colors.get(row["action"], "#64748b")
            st.markdown(f"""
            <div class="log-line">
                <span style="color:#4ade80">{row['timestamp']}</span>
                &nbsp;&nbsp;<b style="color:#e2e8f0">{row['actor']}</b>
                → <span style="color:{color}">{row['action']}</span>
                <span style="color:#475569"> {row['target'] or ''}</span>
            </div>""", unsafe_allow_html=True)

        if not logs_df.empty:
            st.download_button(
                "📥 Export Logs",
                data=logs_df.to_csv(index=False),
                file_name=f"logs_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv"
            )

# ─────────────────────────────────────────────
# MAIN ROUTER
# ─────────────────────────────────────────────
def main():
    # Ensure DB exists (in case head_only.py wasn't run first)
    if not os.path.exists(DB_PATH):
        conn = sqlite3.connect(DB_PATH)
        conn.close()
        st.warning("⚠️ Database not initialised. Please run head_only.py first to set up the system.")
        return

    if not st.session_state["logged_in"]:
        render_login()
        return

    render_sidebar()

    page = st.session_state["current_page"]

    if page == "dashboard":
        render_dashboard()
    elif page == "students":
        render_students()
    elif page == "teachers":
        if st.session_state["role"] == "Admin":
            render_teachers()
        else:
            st.warning("Access restricted to Admin role.")
    elif page == "attendance":
        render_attendance()
    elif page == "marks":
        render_marks()
    elif page == "assignments":
        render_assignments()
    elif page == "announcements":
        render_announcements()
    elif page == "reports":
        if st.session_state["role"] == "Admin":
            render_reports()
        else:
            st.warning("Reports are available to Admin role only.")
    elif page == "ai":
        render_ai()
    elif page == "chatbot":
        render_chatbot()
    elif page == "logs":
        if st.session_state["role"] == "Admin":
            render_logs()
        else:
            st.warning("Logs are available to Admin role only.")
    else:
        render_dashboard()

if __name__ == "__main__":
    main()
