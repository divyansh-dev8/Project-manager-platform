import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
import database as db


def fresh_conn(tmp_path):
    return db.init_db(str(tmp_path / "test.db"))


def test_project_and_task_flow(tmp_path):
    conn = fresh_conn(tmp_path)
    pid = db.add_project(conn, "Research Paper", owner="Divyansh")
    tid = db.add_task(conn, pid, "Literature review", priority="High",
                      due_date=(date.today() - timedelta(days=1)).isoformat())
    stats = db.dashboard_stats(conn)
    assert stats["total_projects"] == 1
    assert stats["total_tasks"] == 1
    assert stats["overdue_tasks"] == 1

    db.update_task_status(conn, tid, "Done")
    stats = db.dashboard_stats(conn)
    assert stats["done_tasks"] == 1
    assert stats["completion_pct"] == 100.0
    assert stats["overdue_tasks"] == 0


def test_seed_demo_data_only_once(tmp_path):
    conn = fresh_conn(tmp_path)
    assert db.seed_demo_data(conn) is True
    assert db.seed_demo_data(conn) is False
    assert db.dashboard_stats(conn)["total_tasks"] == 7


def test_invalid_status_rejected(tmp_path):
    conn = fresh_conn(tmp_path)
    pid = db.add_project(conn, "X")
    try:
        db.add_task(conn, pid, "Y", status="Galat")
        assert False, "should have raised"
    except ValueError:
        pass
