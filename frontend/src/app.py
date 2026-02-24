import streamlit as st
from streamlit_autorefresh import st_autorefresh
from datetime import datetime, timezone
from api_client import (
    login_user, register_user, get_tasks, 
    create_task, update_task_status, delete_task, get_archived_tasks, edit_task
)

# --- INITIALIZATION ---
if "token" not in st.session_state:
    st.session_state["token"] = None
if "auth_view" not in st.session_state:
    st.session_state["auth_view"] = "login"
# This "Memory Log" stores the status of tasks to detect flips
if "status_log" not in st.session_state:
    st.session_state.status_log = {}
if "persistent_alerts" not in st.session_state:
    st.session_state.persistent_alerts = []

def format_date(iso_string):
    if not iso_string:
        return "No deadline"
    try:
        dt = datetime.fromisoformat(iso_string.replace("Z", "+00:00"))
        return dt.strftime("%b %d, %I:%M %p")
    except:
        return str(iso_string)

def get_urgency_status(iso_string):
    if not iso_string:
        return "Normal", "gray", "⚪ No Deadline"
    try:
        due_date = datetime.fromisoformat(iso_string.replace("Z", "+00:00"))
        now = datetime.now(timezone.utc)
        diff = (due_date - now).total_seconds()
        if diff < 0:
            return "Overdue", "red", "🚨 OVERDUE"
        elif diff <= 86400:
            return "Urgent", "orange", "⏳ Due Soon (within 24h)"
        else:
            return "Normal", "blue", "📅 Upcoming"
    except:
        return "Normal", "gray", "📅 Date Pending"

# --- SIDEBAR AUTH ---
with st.sidebar:
    st.title("🚀 TaskPulse")
    if not st.session_state.token:
        if st.session_state.auth_view == "login":
            st.subheader("Login")
            u_login = st.text_input("Username")
            p_login = st.text_input("Password", type="password")
            if st.button("Sign In", use_container_width=True, type="primary"):
                res = login_user(u_login, p_login)
                if res.status_code == 200:
                    st.session_state.token = res.json().get("access_token")
                    st.rerun()
                else:
                    st.error("Invalid credentials")
            st.caption("Don't have an account?")
            if st.button("Register Here"):
                st.session_state.auth_view = "register"
                st.rerun()
        else:
            st.subheader("Create Account")
            u_reg = st.text_input("New Username")
            p_reg = st.text_input("New Password", type="password")
            if st.button("Sign Up", use_container_width=True, type="primary"):
                res = register_user(u_reg, p_reg)
                if res.status_code == 200:
                    st.success("Account created! Sign in below.")
                    st.session_state.auth_view = "login"
                    st.rerun()
                else:
                    error_msg = res.json().get("detail", "Error creating account")
                    st.error(error_msg)
            if st.button("Back to Login"):
                st.session_state.auth_view = "login"
                st.rerun()
    else:
        st.write("Logged in ✅")
        if st.button("Logout", use_container_width=True):
            st.session_state.token = None
            st.rerun()

# --- WELCOME SCREEN ---
if not st.session_state.token:
    st.title("TaskPulse")
    st.write("Your minimalist workspace. Please login to continue.")
    st.stop()

# --- LOGGED IN AREA: START PULSE ---
st_autorefresh(interval=60000, key="pulsecheck")

# 1. Fetch data immediately
res = get_tasks(st.session_state.token)
if res.status_code == 200:
    active_tasks = res.json()

    # --- 2. NOTIFICATION LOGIC (THE STATUS FLIP CHECK) ---
    for task in active_tasks:
        current_status, _, _ = get_urgency_status(task.get('due_date'))
        last_status = st.session_state.status_log.get(task['id'])

        if last_status is not None and last_status != current_status:
            if current_status == "Overdue":
                new_alert = f"🚨 **Overdue:** {task['title']}"
                if new_alert not in st.session_state.persistent_alerts:
                    st.session_state.persistent_alerts.append(new_alert)
                    
            elif current_status == "Urgent":
                new_alert = f"⏳ **Due Soon:** {task['title']}"
                if new_alert not in st.session_state.persistent_alerts:
                    st.session_state.persistent_alerts.append(new_alert)

        st.session_state.status_log[task['id']] = current_status

    # --- 3. MAIN WORKSPACE UI ---
    st.title("📝 Workspace")

    if st.session_state.persistent_alerts:
            for i, alert in enumerate(st.session_state.persistent_alerts):
                with st.container(border=True):
                    c_msg, c_close = st.columns([0.9, 0.1])
                    with c_msg:
                        st.markdown(alert)
                    with c_close:
                        if st.button("✖", key=f"clr_{i}", help="Dismiss"):
                            st.session_state.persistent_alerts.pop(i)
                            st.rerun()

    # Metrics Row
    overdue_count = 0 
    urgent_count = 0
    for t in active_tasks:
        stat, _ , _ = get_urgency_status(t.get('due_date'))
        if stat == 'Overdue':
            overdue_count +=1 
        if stat == 'Urgent':
            urgent_count +=1 
    
    m1, m2, m3 = st.columns(3)
    m1.metric("Total Active", len(active_tasks))
    m2.metric("Overdue", overdue_count, delta_color="inverse")
    m3.metric("Due in 24h", urgent_count)
    st.divider()

    with st.expander("➕ New Task", expanded=False):
        t_title = st.text_input("Title")
        t_desc = st.text_area("Description")
        set_due = st.toggle("Add deadline")
        due_dt_str = None
        if set_due:
            d_col, t_col = st.columns(2)
            due_dt_str = datetime.combine(d_col.date_input("Date"), t_col.time_input("Time",step=300)).isoformat()
        if st.button("Create", type="primary"):
            if t_title:
                create_task(st.session_state.token, t_title, t_desc, due_dt_str)
                st.toast('Task Created')
                st.rerun()

    # Layout for Tasks
    col_main, col_archive = st.columns([2, 1])

    with col_main:
        st.subheader("Active Tasks")
        for task in active_tasks:
            status_name, color, label = get_urgency_status(task.get('due_date'))
            with st.container(border=True):
                st.markdown(f":{color}[**{label}**]")
                c_check, c_body, c_menu = st.columns([0.4, 4, 0.6])
                with c_check:
                    if st.checkbox("Mark", key=f"chk_{task['id']}", label_visibility="collapsed"):
                        update_task_status(st.session_state.token, task['id'], "completed")
                        st.rerun()
                with c_body:
                    st.markdown(f"### :red[{task['title']}]" if status_name == "Overdue" else f"**{task['title']}**")
                    if task['description']:
                        st.caption(task['description'])
                    st.caption(f"📅 {format_date(task.get('due_date'))}")
                with c_menu:
                    with st.popover("⋮"):
                        if st.button("Edit", key=f"eb_{task['id']}", use_container_width=True):
                            st.session_state[f"ed_{task['id']}"] = True
                        if st.button("Delete", key=f"db_{task['id']}", use_container_width=True):
                            delete_task(st.session_state.token, task['id'])
                            st.rerun()
                
                if st.session_state.get(f"ed_{task['id']}", False):
                    et = st.text_input("Edit Title", value=task['title'], key=f"t_{task['id']}")
                    ed = st.text_area("Edit Desc", value=task['description'] or "", key=f"d_{task['id']}")
                    if st.button("Update", key=f"u_{task['id']}", type="primary"):
                        edit_task(st.session_state.token, task['id'], et, ed, task.get('due_date'))
                        st.session_state[f"ed_{task['id']}"] = False
                        st.rerun()

    with col_archive:
        st.subheader("Completed")
        with st.expander('View task history',expanded = False):
            arch_res = get_archived_tasks(st.session_state.token)
            if arch_res.status_code == 200:
                arch_tasks = arch_res.json()
                if not arch_tasks:
                    st.caption("No history yet.")
                else:
                    # height=400 keeps it from taking up too much vertical space
                    with st.container(height=400):
                        for a_task in arch_tasks:
                            st.markdown(f"✅ ~~{a_task['title']}~~")
                            st.caption(f"Done: {format_date(a_task.get('due_date'))}")
                            st.divider()