# ============================================================
# head_only.py — SUPER ADMIN PANEL (HEAD USE ONLY)
# Smart Student Database Management System
# ============================================================

import streamlit as st
import sqlite3
import hashlib
import pandas as pd
from datetime import datetime
import os

# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="HEAD ADMIN PANEL",
    page_icon="🔐",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
# DARK THEME CSS
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&family=Syne:wght@400;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Syne', sans-serif;
    background-color: #0a0a0f;
    color: #e2e8f0;
}
.main { background-color: #0a0a0f; }
.stApp { background-color: #0a0a0f; }

section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0f0f1a 0%, #12121f 100%);
    border-right: 1px solid #1e1e3a;
}

.stButton > button {
    background: linear-gradient(135deg, #6c2bd9, #9f1ef0);
    color: white;
    border: none;
    border-radius: 8px;
    font-family: 'Syne', sans-serif;
    font-weight: 700;
    padding: 0.5rem 1.2rem;
    transition: all 0.2s ease;
}
.stButton > button:hover {
    transform: translateY(-1px);
    box-shadow: 0 4px 20px rgba(108, 43, 217, 0.5);
}

.metric-card {
    background: linear-gradient(135deg, #12121f 0%, #1a1a2e 100%);
    border: 1px solid #2a2a4a;
    border-radius: 12px;
    padding: 1.2rem 1.5rem;
    margin-bottom: 1rem;
}
.metric-card h3 { color: #a78bfa; font-size: 0.85rem; margin: 0 0 0.3rem 0; text-transform: uppercase; letter-spacing: 0.08em; }
.metric-card h1 { color: #fff; font-size: 2rem; margin: 0; font-weight: 800; }

.head-title {
    font-family: 'Syne', sans-serif;
    font-size: 1.8rem;
    font-weight: 800;
    background: linear-gradient(135deg, #a78bfa, #f472b6);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 0.3rem;
}
.head-sub { color: #64748b; font-size: 0.9rem; margin-bottom: 2rem; }

.user-row {
    background: #12121f;
    border: 1px solid #1e1e3a;
    border-radius: 10px;
    padding: 1rem 1.5rem;
    margin-bottom: 0.6rem;
    display: flex;
    align-items: center;
    justify-content: space-between;
}

.role-badge-admin {
    background: linear-gradient(135deg, #6c2bd9, #9f1ef0);
    color: white;
    border-radius: 20px;
    padding: 0.2rem 0.8rem;
    font-size: 0.75rem;
    font-weight: 700;
}
.role-badge-teacher {
    background: linear-gradient(135deg, #0ea5e9, #06b6d4);
    color: white;
    border-radius: 20px;
    padding: 0.2rem 0.8rem;
    font-size: 0.75rem;
    font-weight: 700;
}

.log-entry {
    background: #0d0d1a;
    border-left: 3px solid #6c2bd9;
    padding: 0.5rem 1rem;
    margin-bottom: 0.4rem;
    border-radius: 0 6px 6px 0;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.8rem;
    color: #94a3b8;
}

.stTextInput > div > div > input,
.stSelectbox > div > div > select {
    background-color: #12121f !important;
    color: #e2e8f0 !important;
    border: 1px solid #2a2a4a !important;
    border-radius: 8px !important;
}

div[data-testid="stDataFrame"] { border-radius: 10px; overflow: hidden; }

.alert-success {
    background: rgba(16, 185, 129, 0.1);
    border: 1px solid #10b981;
    border-radius: 8px;
    padding: 0.7rem 1rem;
    color: #10b981;
    margin: 0.5rem 0;
}
.alert-error {
    background: rgba(239, 68, 68, 0.1);
    border: 1px solid #ef4444;
    border-radius: 8px;
    padding: 0.7rem 1rem;
    color: #ef4444;
    margin: 0.5rem 0;
}
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# CONSTANTS — HARDCODED HEAD CREDENTIALS
# ─────────────────────────────────────────────
HEAD_USERNAME = "head_admin"
HEAD_PASSWORD = "head@123"
DB_PATH = "school_management.db"

# ─────────────────────────────────────────────
# DATABASE INITIALISATION
# ─────────────────────────────────────────────
def init_db():
    """Initialise all required database tables."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # Users table
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('Admin', 'Teacher')),
            created_at TEXT NOT NULL,
            is_active INTEGER DEFAULT 1
        )
    """)

    # Activity logs table
    c.execute("""
        CREATE TABLE IF NOT EXISTS activity_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            actor TEXT NOT NULL,
            action TEXT NOT NULL,
            target TEXT,
            timestamp TEXT NOT NULL,
            ip_address TEXT DEFAULT 'N/A'
        )
    """)

    # Students table
    c.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            class TEXT NOT NULL,
            section TEXT NOT NULL,
            roll_number INTEGER,
            gender TEXT,
            dob TEXT,
            guardian_name TEXT,
            contact TEXT,
            email TEXT,
            address TEXT,
            enrollment_date TEXT,
            is_active INTEGER DEFAULT 1
        )
    """)

    # Attendance table
    c.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT NOT NULL,
            date TEXT NOT NULL,
            status TEXT NOT NULL CHECK(status IN ('Present', 'Absent', 'Late')),
            marked_by TEXT,
            class TEXT,
            UNIQUE(student_id, date)
        )
    """)

    # Marks table
    c.execute("""
        CREATE TABLE IF NOT EXISTS marks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT NOT NULL,
            subject TEXT NOT NULL,
            exam_type TEXT NOT NULL,
            marks_obtained REAL NOT NULL,
            total_marks REAL NOT NULL,
            grade TEXT,
            entered_by TEXT,
            date TEXT NOT NULL,
            class TEXT
        )
    """)

    # Assignments table
    c.execute("""
        CREATE TABLE IF NOT EXISTS assignments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            class TEXT NOT NULL,
            subject TEXT NOT NULL,
            deadline TEXT NOT NULL,
            created_by TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    # Announcements table
    c.execute("""
        CREATE TABLE IF NOT EXISTS announcements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            created_by TEXT NOT NULL,
            created_at TEXT NOT NULL,
            is_active INTEGER DEFAULT 1
        )
    """)

    conn.commit()
    conn.close()

# ─────────────────────────────────────────────
# UTILITY FUNCTIONS
# ─────────────────────────────────────────────
def hash_password(password: str) -> str:
    """Return SHA-256 hash of a password."""
    return hashlib.sha256(password.encode()).hexdigest()

def get_connection():
    """Return SQLite connection."""
    return sqlite3.connect(DB_PATH)

def log_activity(actor: str, action: str, target: str = ""):
    """Insert an activity log entry."""
    try:
        conn = get_connection()
        c = conn.cursor()
        c.execute(
            "INSERT INTO activity_logs (actor, action, target, timestamp) VALUES (?,?,?,?)",
            (actor, action, target, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        )
        conn.commit()
        conn.close()
    except Exception as e:
        pass  # Non-critical — never crash on logging failure

def get_all_users():
    """Return all users as a DataFrame."""
    conn = get_connection()
    df = pd.read_sql_query(
        "SELECT id, username, role, created_at, is_active FROM users ORDER BY created_at DESC",
        conn
    )
    conn.close()
    return df

def user_exists(username: str) -> bool:
    """Check if a username is already taken."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT id FROM users WHERE username = ?", (username,))
    result = c.fetchone()
    conn.close()
    return result is not None

def create_user(username: str, password: str, role: str) -> tuple:
    """
    Create a new user.
    Returns (True, msg) on success or (False, msg) on failure.
    """
    if not username.strip() or not password.strip():
        return False, "Username and password cannot be empty."
    if len(password) < 6:
        return False, "Password must be at least 6 characters."
    if user_exists(username):
        return False, f"Username '{username}' already exists."
    try:
        conn = get_connection()
        c = conn.cursor()
        c.execute(
            "INSERT INTO users (username, password_hash, role, created_at) VALUES (?,?,?,?)",
            (username.strip(), hash_password(password), role,
             datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        )
        conn.commit()
        conn.close()
        log_activity(HEAD_USERNAME, "CREATE_USER", f"{username} [{role}]")
        return True, f"User '{username}' created successfully as {role}."
    except Exception as e:
        return False, f"Database error: {str(e)}"

def delete_user(user_id: int, username: str) -> tuple:
    """Permanently delete a user by ID."""
    try:
        conn = get_connection()
        c = conn.cursor()
        c.execute("DELETE FROM users WHERE id = ?", (user_id,))
        conn.commit()
        conn.close()
        log_activity(HEAD_USERNAME, "DELETE_USER", username)
        return True, f"User '{username}' deleted."
    except Exception as e:
        return False, f"Error: {str(e)}"

def update_user_role(user_id: int, username: str, new_role: str) -> tuple:
    """Update a user's role."""
    try:
        conn = get_connection()
        c = conn.cursor()
        c.execute("UPDATE users SET role = ? WHERE id = ?", (new_role, user_id))
        conn.commit()
        conn.close()
        log_activity(HEAD_USERNAME, "UPDATE_ROLE", f"{username} → {new_role}")
        return True, f"Role updated to {new_role} for '{username}'."
    except Exception as e:
        return False, f"Error: {str(e)}"

def reset_password(user_id: int, username: str, new_password: str) -> tuple:
    """Reset a user's password."""
    if len(new_password) < 6:
        return False, "New password must be at least 6 characters."
    try:
        conn = get_connection()
        c = conn.cursor()
        c.execute(
            "UPDATE users SET password_hash = ? WHERE id = ?",
            (hash_password(new_password), user_id)
        )
        conn.commit()
        conn.close()
        log_activity(HEAD_USERNAME, "RESET_PASSWORD", username)
        return True, f"Password reset for '{username}'."
    except Exception as e:
        return False, f"Error: {str(e)}"

def toggle_user_status(user_id: int, username: str, current_status: int) -> tuple:
    """Toggle user active/inactive status."""
    new_status = 0 if current_status else 1
    label = "activated" if new_status else "deactivated"
    try:
        conn = get_connection()
        c = conn.cursor()
        c.execute("UPDATE users SET is_active = ? WHERE id = ?", (new_status, user_id))
        conn.commit()
        conn.close()
        log_activity(HEAD_USERNAME, f"USER_{label.upper()}", username)
        return True, f"User '{username}' {label}."
    except Exception as e:
        return False, f"Error: {str(e)}"

def get_activity_logs(limit: int = 100) -> pd.DataFrame:
    """Return recent activity logs."""
    conn = get_connection()
    df = pd.read_sql_query(
        "SELECT * FROM activity_logs ORDER BY timestamp DESC LIMIT ?",
        conn, params=(limit,)
    )
    conn.close()
    return df

def get_system_stats() -> dict:
    """Return high-level system statistics."""
    conn = get_connection()
    c = conn.cursor()
    stats = {}
    c.execute("SELECT COUNT(*) FROM users WHERE is_active = 1"); stats["active_users"] = c.fetchone()[0]
    c.execute("SELECT COUNT(*) FROM users WHERE role = 'Teacher'"); stats["teachers"] = c.fetchone()[0]
    c.execute("SELECT COUNT(*) FROM users WHERE role = 'Admin'"); stats["admins"] = c.fetchone()[0]
    c.execute("SELECT COUNT(*) FROM students WHERE is_active = 1"); stats["students"] = c.fetchone()[0]
    c.execute("SELECT COUNT(*) FROM activity_logs"); stats["total_logs"] = c.fetchone()[0]
    conn.close()
    return stats

# ─────────────────────────────────────────────
# SESSION STATE INITIALISATION
# ─────────────────────────────────────────────
if "head_logged_in" not in st.session_state:
    st.session_state["head_logged_in"] = False

# ─────────────────────────────────────────────
# LOGIN PAGE
# ─────────────────────────────────────────────
def render_login():
    st.markdown("""
    <div style="max-width:420px; margin:8vh auto 0; background:linear-gradient(135deg,#12121f,#1a1a2e);
         border:1px solid #2a2a4a; border-radius:16px; padding:2.5rem 2rem; text-align:center;">
        <div style="font-size:3rem; margin-bottom:0.5rem;">🔐</div>
        <div style="font-family:'Syne',sans-serif; font-size:1.5rem; font-weight:800;
             background:linear-gradient(135deg,#a78bfa,#f472b6);
             -webkit-background-clip:text; -webkit-text-fill-color:transparent;">
             HEAD ADMIN LOGIN
        </div>
        <div style="color:#64748b; font-size:0.85rem; margin-bottom:1.5rem;">
            Restricted Access — Authorised Personnel Only
        </div>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        username = st.text_input("🧑 Username", placeholder="head_admin", key="login_user")
        password = st.text_input("🔑 Password", type="password", placeholder="••••••••", key="login_pass")
        if st.button("🚀 LOGIN TO HEAD PANEL", use_container_width=True):
            if username == HEAD_USERNAME and password == HEAD_PASSWORD:
                st.session_state["head_logged_in"] = True
                log_activity(HEAD_USERNAME, "HEAD_LOGIN", "Successful")
                st.toast("✅ Welcome, Head Admin!", icon="🔐")
                st.rerun()
            else:
                st.error("❌ Invalid credentials. Access denied.")
                log_activity("UNKNOWN", "FAILED_HEAD_LOGIN", username)

# ─────────────────────────────────────────────
# DASHBOARD PAGE
# ─────────────────────────────────────────────
def render_dashboard():
    st.markdown('<div class="head-title">🔐 HEAD ADMIN PANEL</div>', unsafe_allow_html=True)
    st.markdown('<div class="head-sub">System Overview & User Control Centre</div>', unsafe_allow_html=True)

    stats = get_system_stats()

    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        st.markdown(f"""
        <div class="metric-card">
            <h3>Active Users</h3>
            <h1>{stats['active_users']}</h1>
        </div>""", unsafe_allow_html=True)
    with c2:
        st.markdown(f"""
        <div class="metric-card">
            <h3>Teachers</h3>
            <h1>{stats['teachers']}</h1>
        </div>""", unsafe_allow_html=True)
    with c3:
        st.markdown(f"""
        <div class="metric-card">
            <h3>Admins</h3>
            <h1>{stats['admins']}</h1>
        </div>""", unsafe_allow_html=True)
    with c4:
        st.markdown(f"""
        <div class="metric-card">
            <h3>Students</h3>
            <h1>{stats['students']}</h1>
        </div>""", unsafe_allow_html=True)
    with c5:
        st.markdown(f"""
        <div class="metric-card">
            <h3>Activity Logs</h3>
            <h1>{stats['total_logs']}</h1>
        </div>""", unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("### 📋 Recent Activity")
    logs = get_activity_logs(limit=20)
    if logs.empty:
        st.info("No activity logs yet.")
    else:
        for _, row in logs.iterrows():
            st.markdown(f"""
            <div class="log-entry">
                [{row['timestamp']}] &nbsp; <b style="color:#a78bfa">{row['actor']}</b>
                → {row['action']} &nbsp; <span style="color:#f472b6">{row['target'] or ''}</span>
            </div>""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# CREATE USER PAGE
# ─────────────────────────────────────────────
def render_create_user():
    st.markdown('<div class="head-title">➕ Create New User</div>', unsafe_allow_html=True)
    st.markdown('<div class="head-sub">Add teachers or admin staff to the system</div>', unsafe_allow_html=True)

    with st.form("create_user_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            new_username = st.text_input("👤 Username", placeholder="e.g. teacher_ahmed")
            new_password = st.text_input("🔑 Password", type="password", placeholder="Min. 6 characters")
        with col2:
            confirm_password = st.text_input("🔑 Confirm Password", type="password", placeholder="Repeat password")
            role = st.selectbox("🎭 Role", ["Teacher", "Admin"])
        submitted = st.form_submit_button("✅ Create User", use_container_width=True)

    if submitted:
        if new_password != confirm_password:
            st.error("❌ Passwords do not match.")
        else:
            with st.spinner("Creating user..."):
                success, msg = create_user(new_username, new_password, role)
            if success:
                st.success(f"✅ {msg}")
                st.toast("User created!", icon="🎉")
            else:
                st.error(f"❌ {msg}")

    st.markdown("---")
    st.markdown("#### 📄 Current Users Preview")
    df = get_all_users()
    if df.empty:
        st.info("No users created yet.")
    else:
        df["is_active"] = df["is_active"].map({1: "✅ Active", 0: "❌ Inactive"})
        st.dataframe(df, use_container_width=True, hide_index=True)

# ─────────────────────────────────────────────
# MANAGE USERS PAGE
# ─────────────────────────────────────────────
def render_manage_users():
    st.markdown('<div class="head-title">👥 User Management</div>', unsafe_allow_html=True)
    st.markdown('<div class="head-sub">View, edit, delete and reset user credentials</div>', unsafe_allow_html=True)

    df = get_all_users()
    if df.empty:
        st.info("No users in the system yet. Create users first.")
        return

    search = st.text_input("🔍 Search by username or role", placeholder="Type to filter...")
    if search:
        df = df[df["username"].str.contains(search, case=False) |
                df["role"].str.contains(search, case=False)]

    st.markdown(f"**{len(df)} user(s) found**")
    st.markdown("---")

    for _, row in df.iterrows():
        with st.container():
            col1, col2, col3, col4, col5 = st.columns([3, 2, 2, 2, 2])
            with col1:
                badge_class = "role-badge-admin" if row["role"] == "Admin" else "role-badge-teacher"
                status_icon = "🟢" if row["is_active"] in [1, "✅ Active"] else "🔴"
                st.markdown(f"""
                <div style="padding:0.3rem 0;">
                    {status_icon} <b style="color:#e2e8f0">{row['username']}</b>
                    &nbsp;<span class="{badge_class}">{row['role']}</span>
                </div>""", unsafe_allow_html=True)
            with col2:
                st.caption(f"📅 {row['created_at'][:10]}")
            with col3:
                new_role = st.selectbox("Role", ["Admin", "Teacher"],
                    index=0 if row["role"] == "Admin" else 1,
                    key=f"role_{row['id']}", label_visibility="collapsed")
                if st.button("💾 Update", key=f"updrole_{row['id']}"):
                    ok, msg = update_user_role(row["id"], row["username"], new_role)
                    st.toast(msg)
                    st.rerun()
            with col4:
                new_pw = st.text_input("New PW", type="password", key=f"pw_{row['id']}",
                                       label_visibility="collapsed", placeholder="New password")
                if st.button("🔄 Reset PW", key=f"resetpw_{row['id']}"):
                    if new_pw:
                        ok, msg = reset_password(row["id"], row["username"], new_pw)
                        st.toast(msg)
                    else:
                        st.toast("Enter a new password first", icon="⚠️")
            with col5:
                if st.button(f"🗑️ Delete", key=f"del_{row['id']}"):
                    st.session_state[f"confirm_delete_{row['id']}"] = True

                if st.session_state.get(f"confirm_delete_{row['id']}", False):
                    st.warning(f"Delete **{row['username']}**?")
                    dcol1, dcol2 = st.columns(2)
                    with dcol1:
                        if st.button("✅ Yes", key=f"yes_del_{row['id']}"):
                            ok, msg = delete_user(row["id"], row["username"])
                            st.toast(msg)
                            del st.session_state[f"confirm_delete_{row['id']}"]
                            st.rerun()
                    with dcol2:
                        if st.button("❌ No", key=f"no_del_{row['id']}"):
                            del st.session_state[f"confirm_delete_{row['id']}"]
                            st.rerun()
            st.markdown("<hr style='border-color:#1e1e3a; margin:0.4rem 0;'>", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# ACTIVITY LOGS PAGE
# ─────────────────────────────────────────────
def render_activity_logs():
    st.markdown('<div class="head-title">📋 Activity Logs</div>', unsafe_allow_html=True)
    st.markdown('<div class="head-sub">Complete audit trail of all system actions</div>', unsafe_allow_html=True)

    col1, col2 = st.columns([2, 1])
    with col1:
        search = st.text_input("🔍 Filter logs", placeholder="Search by actor, action, or target...")
    with col2:
        limit = st.selectbox("Show last", [50, 100, 200, 500], index=1)

    logs = get_activity_logs(limit=limit)

    if search:
        mask = (
            logs["actor"].str.contains(search, case=False, na=False) |
            logs["action"].str.contains(search, case=False, na=False) |
            logs["target"].astype(str).str.contains(search, case=False, na=False)
        )
        logs = logs[mask]

    if logs.empty:
        st.info("No logs found.")
        return

    st.markdown(f"**{len(logs)} log entries**")
    for _, row in logs.iterrows():
        action_color = {
            "CREATE_USER": "#10b981",
            "DELETE_USER": "#ef4444",
            "UPDATE_ROLE": "#f59e0b",
            "RESET_PASSWORD": "#6c2bd9",
            "HEAD_LOGIN": "#a78bfa",
            "FAILED_HEAD_LOGIN": "#ef4444",
        }.get(row["action"], "#94a3b8")

        st.markdown(f"""
        <div class="log-entry">
            <span style="color:#4ade80">{row['timestamp']}</span>
            &nbsp;&nbsp;<b style="color:#e2e8f0">{row['actor']}</b>
            &nbsp;→&nbsp;<span style="color:{action_color}">{row['action']}</span>
            &nbsp;&nbsp;<span style="color:#94a3b8">{row['target'] or ''}</span>
        </div>""", unsafe_allow_html=True)

    st.markdown("---")
    if st.button("📥 Export Logs as CSV"):
        csv = logs.to_csv(index=False)
        st.download_button(
            label="⬇️ Download CSV",
            data=csv,
            file_name=f"activity_logs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv"
        )

# ─────────────────────────────────────────────
# DATABASE SETTINGS PAGE
# ─────────────────────────────────────────────
def render_db_settings():
    st.markdown('<div class="head-title">⚙️ Database Settings</div>', unsafe_allow_html=True)
    st.markdown('<div class="head-sub">Manage database health and exports</div>', unsafe_allow_html=True)

    stats = get_system_stats()
    st.markdown("#### 📊 Database Statistics")

    col1, col2 = st.columns(2)
    with col1:
        for key, val in stats.items():
            st.markdown(f"""
            <div class="metric-card" style="padding:0.8rem 1.2rem;">
                <h3>{key.replace('_', ' ').title()}</h3>
                <h1 style="font-size:1.5rem;">{val}</h1>
            </div>""", unsafe_allow_html=True)
    with col2:
        st.markdown("#### 🗄️ Tables in Database")
        conn = get_connection()
        c = conn.cursor()
        c.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [t[0] for t in c.fetchall()]
        for t in tables:
            c.execute(f"SELECT COUNT(*) FROM {t}")
            count = c.fetchone()[0]
            st.markdown(f"""
            <div style="background:#12121f; border:1px solid #1e1e3a; border-radius:8px;
                 padding:0.6rem 1rem; margin-bottom:0.4rem; display:flex; justify-content:space-between;">
                <span style="color:#a78bfa">📋 {t}</span>
                <span style="color:#94a3b8">{count} rows</span>
            </div>""", unsafe_allow_html=True)
        conn.close()

    st.markdown("---")
    st.markdown("#### 💾 Export All Users")
    df = get_all_users()
    if not df.empty:
        csv = df.to_csv(index=False)
        st.download_button("⬇️ Download Users CSV", data=csv,
                           file_name="users_export.csv", mime="text/csv")

    st.markdown("---")
    st.markdown("#### ⚠️ Danger Zone")
    with st.expander("🚨 Clear Activity Logs (Irreversible)"):
        confirm = st.text_input("Type DELETE_LOGS to confirm:")
        if st.button("🗑️ Clear All Logs"):
            if confirm == "DELETE_LOGS":
                conn = get_connection()
                conn.execute("DELETE FROM activity_logs")
                conn.commit()
                conn.close()
                st.success("All logs cleared.")
                st.rerun()
            else:
                st.error("Confirmation text does not match.")

# ─────────────────────────────────────────────
# SIDEBAR NAVIGATION
# ─────────────────────────────────────────────
def render_sidebar():
    with st.sidebar:
        st.markdown("""
        <div style="text-align:center; padding:1rem 0 0.5rem;">
            <div style="font-size:2rem;">🔐</div>
            <div style="font-family:'Syne',sans-serif; font-weight:800; font-size:1rem;
                 background:linear-gradient(135deg,#a78bfa,#f472b6);
                 -webkit-background-clip:text; -webkit-text-fill-color:transparent;">
                HEAD PANEL
            </div>
            <div style="color:#475569; font-size:0.75rem; margin-top:0.2rem;">
                head_admin
            </div>
        </div>
        <hr style="border-color:#1e1e3a; margin:0.8rem 0;">
        """, unsafe_allow_html=True)

        page = st.radio(
            "Navigation",
            ["🏠 Dashboard", "➕ Create User", "👥 Manage Users",
             "📋 Activity Logs", "⚙️ DB Settings"],
            label_visibility="collapsed"
        )

        st.markdown("<br><br>", unsafe_allow_html=True)
        if st.button("🚪 Logout", use_container_width=True):
            log_activity(HEAD_USERNAME, "HEAD_LOGOUT", "")
            st.session_state["head_logged_in"] = False
            st.rerun()

        st.markdown("""
        <hr style="border-color:#1e1e3a; margin:0.8rem 0;">
        <div style="color:#334155; font-size:0.7rem; text-align:center;">
            Smart SMS v1.0 · Head Panel
        </div>
        """, unsafe_allow_html=True)

    return page

# ─────────────────────────────────────────────
# MAIN ENTRY POINT
# ─────────────────────────────────────────────
def main():
    init_db()

    if not st.session_state["head_logged_in"]:
        render_login()
        return

    page = render_sidebar()

    if page == "🏠 Dashboard":
        render_dashboard()
    elif page == "➕ Create User":
        render_create_user()
    elif page == "👥 Manage Users":
        render_manage_users()
    elif page == "📋 Activity Logs":
        render_activity_logs()
    elif page == "⚙️ DB Settings":
        render_db_settings()

if __name__ == "__main__":
    main()
