"""Project Manager Platform — a Streamlit app by Divyansh Diwakar.

Manage projects and tasks with a Kanban board, deadlines, priorities
and an analytics dashboard. Data is stored in SQLite.
Run:  streamlit run app.py
"""
from datetime import date

import pandas as pd
import streamlit as st

import database as db

st.set_page_config(page_title="Project Manager Platform", page_icon="📋", layout="wide")


@st.cache_resource
def get_conn():
    conn = db.init_db()
    db.seed_demo_data(conn)
    return conn


conn = get_conn()

st.title("📋 Project Manager Platform")
st.caption("Projects, tasks, deadlines aur progress — sab ek jagah. Built with Python + Streamlit + SQLite.")

# ---------------- Sidebar: create project / task ----------------
with st.sidebar:
    st.header("➕ New Project")
    with st.form("new_project", clear_on_submit=True):
        p_name = st.text_input("Project name")
        p_desc = st.text_area("Description")
        p_owner = st.text_input("Owner")
        p_end = st.date_input("Deadline", value=None)
        if st.form_submit_button("Create Project") and p_name.strip():
            db.add_project(conn, p_name.strip(), p_desc, p_owner,
                           start_date=date.today().isoformat(),
                           end_date=p_end.isoformat() if p_end else None)
            st.success(f"Project '{p_name}' created!")
            st.rerun()

    projects = db.list_projects(conn)
    if projects:
        st.header("➕ New Task")
        with st.form("new_task", clear_on_submit=True):
            project_map = {p["name"]: p["id"] for p in projects}
            t_project = st.selectbox("Project", list(project_map))
            t_title = st.text_input("Task title")
            t_assignee = st.text_input("Assignee")
            t_priority = st.selectbox("Priority", db.PRIORITIES, index=1)
            t_status = st.selectbox("Status", db.STATUSES)
            t_due = st.date_input("Due date", value=None)
            if st.form_submit_button("Add Task") and t_title.strip():
                db.add_task(conn, project_map[t_project], t_title.strip(),
                            assignee=t_assignee, status=t_status,
                            priority=t_priority,
                            due_date=t_due.isoformat() if t_due else None)
                st.success("Task added!")
                st.rerun()

# ---------------- Dashboard ----------------
stats = db.dashboard_stats(conn)
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Projects", stats["total_projects"])
c2.metric("Total Tasks", stats["total_tasks"])
c3.metric("Completed", f'{stats["done_tasks"]} ({stats["completion_pct"]}%)')
c4.metric("⚠️ Overdue", stats["overdue_tasks"])
c5.metric("Due in 7 days", stats["due_next_7_days"])

st.progress(stats["completion_pct"] / 100, text=f'Overall progress: {stats["completion_pct"]}%')

col_a, col_b = st.columns(2)
with col_a:
    st.subheader("Tasks by Status")
    st.bar_chart(pd.Series(stats["by_status"], name="Tasks"))
with col_b:
    st.subheader("Tasks by Priority")
    st.bar_chart(pd.Series(stats["by_priority"], name="Tasks"))

# ---------------- Kanban board ----------------
st.header("🗂️ Kanban Board")
tasks = db.list_tasks(conn)
search = st.text_input("🔍 Search tasks", placeholder="title, assignee ya project...")
if search:
    s = search.lower()
    tasks = [t for t in tasks
             if s in t["title"].lower() or s in (t["assignee"] or "").lower()
             or s in t["project_name"].lower()]

priority_icon = {"Critical": "🔴", "High": "🟠", "Medium": "🟡", "Low": "🟢"}
cols = st.columns(len(db.STATUSES))
for col, status in zip(cols, db.STATUSES):
    with col:
        st.subheader(f"{status} ({sum(1 for t in tasks if t['status'] == status)})")
        for t in [x for x in tasks if x["status"] == status]:
            overdue = (t["due_date"] and t["due_date"] < date.today().isoformat()
                       and status != "Done")
            with st.container(border=True):
                st.markdown(f"**{t['title']}**")
                st.caption(f"📁 {t['project_name']} · 👤 {t['assignee'] or 'Unassigned'}")
                st.caption(f"{priority_icon[t['priority']]} {t['priority']}"
                           + (f" · 📅 {t['due_date']}" if t["due_date"] else "")
                           + (" · ⚠️ OVERDUE" if overdue else ""))
                new_status = st.selectbox(
                    "Move to", db.STATUSES, index=db.STATUSES.index(status),
                    key=f"move_{t['id']}", label_visibility="collapsed")
                if new_status != status:
                    db.update_task_status(conn, t["id"], new_status)
                    st.rerun()
                if st.button("🗑️ Delete", key=f"del_{t['id']}"):
                    db.delete_task(conn, t["id"])
                    st.rerun()

# ---------------- Table + export ----------------
st.header("📊 All Tasks")
if tasks:
    df = pd.DataFrame(tasks)[["id", "title", "project_name", "assignee",
                               "status", "priority", "due_date"]]
    st.dataframe(df, use_container_width=True, hide_index=True)
    st.download_button("⬇️ Download CSV", df.to_csv(index=False),
                       file_name="tasks.csv", mime="text/csv")
else:
    st.info("Abhi koi task nahi hai. Sidebar se pehla project aur task banao.")

st.caption("Made by Divyansh Diwakar · MBA (HBTU Kanpur) + Data Science")
