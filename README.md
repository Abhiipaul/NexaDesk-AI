# NexaDesk AI

Windows desktop productivity app built with Python, CustomTkinter and MySQL.

## Setup (PowerShell)
```powershell
cd D:\Nexadesk-Ai
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env      # then edit .env with your MySQL password
python setup_database.py    # optional: tests connection, creates missing tables
python main.py
```

## Structure
```
main.py              GUI (CustomTkinter): Dashboard, Tasks, Documents, Automation
database/
  __init__.py        public API (from database import add_task, ...)
  connection.py      get_connection(), test_connection()
  schema.py          create_tables()  (CREATE TABLE IF NOT EXISTS)
  activity_db.py     log_activity(), get_recent_activity()
  dashboard_db.py    get_dashboard_stats()
  tasks_db.py        task CRUD
  documents_db.py    document metadata CRUD
  automation_db.py   automation records CRUD
```
Never commit `.env`. AI Assistant and Settings are still placeholders, and
"Active" automations only change a database status (no engine yet).
