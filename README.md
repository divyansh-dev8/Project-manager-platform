# 📋 Project Manager Platform

A simple, practical project-management web app built with **Python, Streamlit and SQLite** —
made for students, freelancers and small teams who want to track projects, tasks,
deadlines and progress in one place, without paying for heavy tools.

**Author:** Divyansh Diwakar — MBA (HBTU Kanpur) + Data Science & ML
**GitHub:** [@divyansh-dev8](https://github.com/divyansh-dev8)
**Live Demo:** https://divyansh-dev8-project-manager-platform-app-igzgdw.streamlit.app/

## ✨ Features

- **Projects** — create projects with owner, description and deadline
- **Kanban board** — To Do → In Progress → In Review → Done, move tasks with one click
- **Priorities** — Low / Medium / High / Critical with colour indicators
- **Deadline tracking** — overdue tasks are flagged automatically, "due in 7 days" counter
- **Analytics dashboard** — total tasks, completion %, tasks by status and priority (charts)
- **Search** — find tasks by title, assignee or project
- **CSV export** — download all tasks for Excel / reporting
- **Persistent storage** — SQLite database, data survives restarts
- **Demo data** — sample projects load automatically on first run

## 🛠️ Tech Stack

| Layer | Tool |
|---|---|
| Language | Python 3 |
| Web UI | Streamlit |
| Database | SQLite |
| Data handling | Pandas |
| Tests | Pytest |

## 🚀 Run Locally

```bash
git clone https://github.com/divyansh-dev8/project-manager-platform.git
cd project-manager-platform
pip install -r requirements.txt
streamlit run app.py
```

Then open http://localhost:8501 in your browser.

## 🧪 Run Tests

```bash
python -m pytest tests/ -v
```

## 📁 Project Structure

```
project-manager-platform/
├── app.py                  # Streamlit UI (dashboard + Kanban board)
├── database.py             # SQLite data layer (testable, UI-independent)
├── requirements.txt
├── tests/
│   └── test_database.py    # unit tests for the data layer
└── README.md
```

## 🗺️ Roadmap

- [ ] User login (multi-user teams)
- [ ] Task comments and file attachments
- [ ] Email/WhatsApp deadline reminders
- [ ] Gantt chart view
- [ ] Deploy on Streamlit Community Cloud

## 📄 License

MIT — free to use and modify.
