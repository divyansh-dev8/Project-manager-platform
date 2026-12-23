"""SQLite data layer for the Project Manager Platform.

Kept separate from the Streamlit UI so the logic can be unit-tested
without running a web server.
"""
import sqlite3
from datetime import date, timedelta
from pathlib import Path

DB_PATH = Path(__file__).parent / "project_manager.db"

STATUSES = ["To Do", "In Progress", "In Review", "Done"]
PRIORITIES = ["Low", "Medium", "High", "Critical"]


def get_connection(db_path=None):
    # check_same_thread=False: Streamlit serves sessions from different
    # threads but shares this cached connection.
    conn = sqlite3.connect(db_path or DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(db_path=None):
    conn = get_connection(db_path)
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT DEFAULT '',
            owner TEXT DEFAULT '',
            status TEXT DEFAULT 'Active',
            start_date TEXT,
            end_date TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id INTEGER NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
            title TEXT NOT NULL,
            description TEXT DEFAULT '',
            assignee TEXT DEFAULT '',
            status TEXT DEFAULT 'To Do',
            priority TEXT DEFAULT 'Medium',
            due_date TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            completed_at TEXT
        );
        """
    )
    conn.commit()
    return conn


def add_project(conn, name, description="", owner="", start_date=None, end_date=None):
    cur = conn.execute(
        "INSERT INTO projects (name, description, owner, start_date, end_date) VALUES (?, ?, ?, ?, ?)",
        (name, description, owner, start_date, end_date),
    )
    conn.commit()
    return cur.lastrowid


def add_task(conn, project_id, title, description="", assignee="",
             status="To Do", priority="Medium", due_date=None):
    if status not in STATUSES:
        raise ValueError(f"Invalid status: {status}")
    if priority not in PRIORITIES:
        raise ValueError(f"Invalid priority: {priority}")
    cur = conn.execute(
        """INSERT INTO tasks (project_id, title, description, assignee, status, priority, due_date)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (project_id, title, description, assignee, status, priority, due_date),
    )
    conn.commit()
    return cur.lastrowid


def update_task_status(conn, task_id, status):
    if status not in STATUSES:
        raise ValueError(f"Invalid status: {status}")
    completed = date.today().isoformat() if status == "Done" else None
    conn.execute(
        "UPDATE tasks SET status = ?, completed_at = ? WHERE id = ?",
        (status, completed, task_id),
    )
    conn.commit()


def delete_task(conn, task_id):
    conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    conn.commit()


def delete_project(conn, project_id):
    conn.execute("DELETE FROM projects WHERE id = ?", (project_id,))
    conn.commit()


def list_projects(conn):
    return [dict(r) for r in conn.execute("SELECT * FROM projects ORDER BY created_at DESC")]


def list_tasks(conn, project_id=None):
    if project_id:
        rows = conn.execute(
            """SELECT t.*, p.name AS project_name FROM tasks t
               JOIN projects p ON p.id = t.project_id
               WHERE t.project_id = ? ORDER BY t.due_date IS NULL, t.due_date""",
            (project_id,),
        )
    else:
        rows = conn.execute(
            """SELECT t.*, p.name AS project_name FROM tasks t
               JOIN projects p ON p.id = t.project_id
               ORDER BY t.due_date IS NULL, t.due_date"""
        )
    return [dict(r) for r in rows]


def dashboard_stats(conn, today=None):
    today = today or date.today()
    tasks = list_tasks(conn)
    total = len(tasks)
    done = sum(1 for t in tasks if t["status"] == "Done")
    overdue = sum(
        1 for t in tasks
        if t["status"] != "Done" and t["due_date"] and t["due_date"] < today.isoformat()
    )
    due_soon = sum(
        1 for t in tasks
        if t["status"] != "Done" and t["due_date"]
        and today.isoformat() <= t["due_date"] <= (today + timedelta(days=7)).isoformat()
    )
    return {
        "total_projects": len(list_projects(conn)),
        "total_tasks": total,
        "done_tasks": done,
        "completion_pct": round(100 * done / total, 1) if total else 0.0,
        "overdue_tasks": overdue,
        "due_next_7_days": due_soon,
        "by_status": {s: sum(1 for t in tasks if t["status"] == s) for s in STATUSES},
        "by_priority": {p: sum(1 for t in tasks if t["priority"] == p) for p in PRIORITIES},
    }


def seed_demo_data(conn):
    """Insert sample projects/tasks only when the database is empty."""
    if list_projects(conn):
        return False
    today = date.today()
    p1 = add_project(conn, "AI Influencer Research Paper",
                     "MBA research: AI vs human influencer trust study",
                     owner="Divyansh",
                     start_date=today.isoformat(),
                     end_date=(today + timedelta(days=60)).isoformat())
    p2 = add_project(conn, "Freelance Excel Dashboard",
                     "Sample sales dashboard for client portfolio",
                     owner="Divyansh",
                     start_date=today.isoformat(),
                     end_date=(today + timedelta(days=14)).isoformat())
    demo_tasks = [
        (p1, "Literature review: 30 papers", "Gap table banana hai", "Divyansh", "In Progress", "High", 7),
        (p1, "Questionnaire design", "Validated scales se adapt karo", "Divyansh", "To Do", "High", 14),
        (p1, "Survey: 300 students", "Human vs AI ad experiment", "Divyansh", "To Do", "Critical", 30),
        (p1, "Data analysis (Python)", "Regression + mediation", "Divyansh", "To Do", "Medium", 45),
        (p2, "Clean messy sales data", "Power Query steps", "Divyansh", "Done", "Medium", -2),
        (p2, "Build pivot dashboard", "Monthly sales + top products", "Divyansh", "In Review", "High", 3),
        (p2, "Fiverr gig publish", "Cover image ready hai", "Divyansh", "To Do", "Medium", 10),
    ]
    for pid, title, desc, who, status, prio, offset in demo_tasks:
        add_task(conn, pid, title, desc, who, status, prio,
                 due_date=(today + timedelta(days=offset)).isoformat())
    return True
