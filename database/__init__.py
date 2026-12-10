"""NexaDesk AI database package - the single public import point.

main.py (and any future module) can simply do:
    from database import add_task, get_tasks, ...
"""

from database.connection import get_connection, test_connection
from database.schema import create_tables
from database.activity_db import log_activity, get_recent_activity
from database.dashboard_db import get_dashboard_stats
from database.tasks_db import (
    add_task,
    get_tasks,
    update_task_status,
    delete_task,
)
from database.documents_db import (
    add_document,
    get_documents,
    delete_document,
)
from database.automation_db import (
    add_automation,
    get_automations,
    update_automation_status,
    delete_automation,
)

__all__ = [
    "get_connection", "test_connection", "create_tables",
    "log_activity", "get_recent_activity", "get_dashboard_stats",
    "add_task", "get_tasks", "update_task_status", "delete_task",
    "add_document", "get_documents", "delete_document",
    "add_automation", "get_automations",
    "update_automation_status", "delete_automation",
]
