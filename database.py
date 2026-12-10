
import os

import pymysql
from dotenv import load_dotenv

load_dotenv()


# ---------- DATABASE CONNECTION ----------

def get_connection():
    return pymysql.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "nexadesk_db"),
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=False
    )


# ---------- CREATE TABLES ----------

def create_tables():
    queries = [
        """
        CREATE TABLE IF NOT EXISTS tasks (
            id INT AUTO_INCREMENT PRIMARY KEY,
            title VARCHAR(255) NOT NULL,
            description TEXT,
            status VARCHAR(30) DEFAULT 'Pending',
            due_date DATE NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS documents (
            id INT AUTO_INCREMENT PRIMARY KEY,
            file_name VARCHAR(255) NOT NULL,
            file_path TEXT,
            file_type VARCHAR(100),
            added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS automations (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(255) NOT NULL,
            description TEXT,
            status VARCHAR(30) DEFAULT 'Inactive',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS activity_logs (
            id INT AUTO_INCREMENT PRIMARY KEY,
            action VARCHAR(255) NOT NULL,
            details TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    ]

    connection = None

    try:
        connection = get_connection()

        with connection.cursor() as cursor:
            for query in queries:
                cursor.execute(query)

        connection.commit()
        print("All NexaDesk tables are ready.")
        return True

    except pymysql.MySQLError as error:
        if connection:
            connection.rollback()
        print(f"Table creation failed: {error}")
        return False

    finally:
        if connection:
            connection.close()


# ---------- ACTIVITY LOGGING ----------

def log_activity(action, details=""):
    connection = None

    try:
        connection = get_connection()

        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO activity_logs (action, details)
                VALUES (%s, %s)
                """,
                (action, details)
            )

        connection.commit()
        return True

    except pymysql.MySQLError as error:
        if connection:
            connection.rollback()
        print(f"Activity log error: {error}")
        return False

    finally:
        if connection:
            connection.close()


# ---------- RECENT ACTIVITY ----------

def get_recent_activity(limit=5):
    connection = None

    try:
        connection = get_connection()

        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT id, action, details, created_at
                FROM activity_logs
                ORDER BY created_at DESC, id DESC
                LIMIT %s
                """,
                (limit,)
            )
            return cursor.fetchall()

    except pymysql.MySQLError as error:
        print(f"Could not retrieve recent activity: {error}")
        return None

    finally:
        if connection:
            connection.close()


# ---------- ADD TASK ----------

def add_task(title, description="", due_date=None):
    connection = None

    try:
        connection = get_connection()

        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO tasks (title, description, due_date)
                VALUES (%s, %s, %s)
                """,
                (title, description, due_date)
            )

        connection.commit()
        log_activity("Task created", title)
        return True

    except pymysql.MySQLError as error:
        if connection:
            connection.rollback()
        print(f"Could not add task: {error}")
        return False

    finally:
        if connection:
            connection.close()


# ---------- GET TASKS ----------

def get_tasks():
    connection = None

    try:
        connection = get_connection()

        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT id, title, description, status,
                       due_date, created_at
                FROM tasks
                ORDER BY
                    CASE WHEN status = 'Pending' THEN 0 ELSE 1 END,
                    id DESC
                """
            )
            return cursor.fetchall()

    except pymysql.MySQLError as error:
        print(f"Could not retrieve tasks: {error}")
        return None

    finally:
        if connection:
            connection.close()


# ---------- UPDATE TASK STATUS ----------

def update_task_status(task_id, status):
    if status not in ("Pending", "Completed"):
        return False

    connection = None

    try:
        connection = get_connection()

        with connection.cursor() as cursor:
            cursor.execute(
                """
                UPDATE tasks
                SET status = %s
                WHERE id = %s
                """,
                (status, task_id)
            )
            updated = cursor.rowcount > 0

        connection.commit()

        if updated:
            action = (
                "Task completed"
                if status == "Completed"
                else "Task reopened"
            )
            log_activity(action, f"Task ID {task_id}")

        return updated

    except pymysql.MySQLError as error:
        if connection:
            connection.rollback()
        print(f"Could not update task: {error}")
        return False

    finally:
        if connection:
            connection.close()


# ---------- DELETE TASK ----------

def delete_task(task_id):
    connection = None

    try:
        connection = get_connection()

        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT title FROM tasks WHERE id = %s",
                (task_id,)
            )
            task = cursor.fetchone()

            if not task:
                return False

            cursor.execute(
                "DELETE FROM tasks WHERE id = %s",
                (task_id,)
            )

        connection.commit()
        log_activity("Task deleted", task["title"])
        return True

    except pymysql.MySQLError as error:
        if connection:
            connection.rollback()
        print(f"Could not delete task: {error}")
        return False

    finally:
        if connection:
            connection.close()


# ---------- ADD DOCUMENT ----------

def add_document(file_name, file_path, file_type):
    connection = None

    try:
        connection = get_connection()

        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT id FROM documents
                WHERE file_path = %s
                """,
                (file_path,)
            )

            if cursor.fetchone():
                return "duplicate"

            cursor.execute(
                """
                INSERT INTO documents (file_name, file_path, file_type)
                VALUES (%s, %s, %s)
                """,
                (file_name, file_path, file_type)
            )

        connection.commit()
        log_activity("Document added", file_name)
        return True

    except pymysql.MySQLError as error:
        if connection:
            connection.rollback()
        print(f"Could not add document: {error}")
        return False

    finally:
        if connection:
            connection.close()


# ---------- GET DOCUMENTS ----------

def get_documents():
    connection = None

    try:
        connection = get_connection()

        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT id, file_name, file_path, file_type, added_at
                FROM documents
                ORDER BY id DESC
                """
            )
            return cursor.fetchall()

    except pymysql.MySQLError as error:
        print(f"Could not retrieve documents: {error}")
        return None

    finally:
        if connection:
            connection.close()


# ---------- DELETE DOCUMENT RECORD ----------

def delete_document(document_id):
    connection = None

    try:
        connection = get_connection()

        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT file_name FROM documents WHERE id = %s",
                (document_id,)
            )
            document = cursor.fetchone()

            if not document:
                return False

            cursor.execute(
                "DELETE FROM documents WHERE id = %s",
                (document_id,)
            )

        connection.commit()
        log_activity("Document removed", document["file_name"])
        return True

    except pymysql.MySQLError as error:
        if connection:
            connection.rollback()
        print(f"Could not delete document record: {error}")
        return False

    finally:
        if connection:
            connection.close()


# ---------- DASHBOARD STATISTICS ----------

def get_dashboard_stats():
    connection = None

    try:
        connection = get_connection()

        with connection.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) AS total FROM tasks")
            total_tasks = cursor.fetchone()["total"]

            cursor.execute(
                """
                SELECT COUNT(*) AS total FROM tasks
                WHERE status = 'Completed'
                """
            )
            completed_tasks = cursor.fetchone()["total"]

            cursor.execute("SELECT COUNT(*) AS total FROM documents")
            total_documents = cursor.fetchone()["total"]

            cursor.execute("SELECT COUNT(*) AS total FROM automations")
            total_automations = cursor.fetchone()["total"]

        return {
            "total_tasks": total_tasks,
            "completed_tasks": completed_tasks,
            "total_documents": total_documents,
            "total_automations": total_automations
        }

    except pymysql.MySQLError as error:
        print(f"Could not load dashboard statistics: {error}")
        return None

    finally:
        if connection:
            connection.close()


# ---------- TEST CONNECTION ----------

def test_connection():
    connection = None

    try:
        connection = get_connection()

        with connection.cursor() as cursor:
            cursor.execute("SELECT DATABASE() AS database_name")
            result = cursor.fetchone()

        print("MySQL connection successful!")
        print(f"Connected database: {result['database_name']}")
        return True

    except pymysql.MySQLError as error:
        print(f"MySQL connection failed: {error}")
        return False

    finally:
        if connection:
            connection.close()


if __name__ == "__main__":
    if test_connection():
        create_tables()
        print("Dashboard statistics:", get_dashboard_stats())
        print("Recent activity:", get_recent_activity())
        print("Documents:", get_documents())


# ---------- AUTOMATION MANAGEMENT ----------

def add_automation(name, description=""):
    connection = None
    try:
        connection = get_connection()
        with connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO automations (name, description, status) VALUES (%s, %s, 'Inactive')",
                (name, description)
            )
            automation_id = cursor.lastrowid
        connection.commit()
        log_activity("Automation created", f"{name} (ID {automation_id})")
        return True
    except pymysql.MySQLError as error:
        if connection:
            connection.rollback()
        print(f"Could not add automation: {error}")
        return False
    finally:
        if connection:
            connection.close()


def get_automations():
    connection = None
    try:
        connection = get_connection()
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT id, name, description, status, created_at FROM automations ORDER BY id DESC"
            )
            return cursor.fetchall()
    except pymysql.MySQLError as error:
        print(f"Could not retrieve automations: {error}")
        return None
    finally:
        if connection:
            connection.close()


def update_automation_status(automation_id, status):
    if status not in ("Active", "Inactive"):
        return False
    connection = None
    try:
        connection = get_connection()
        with connection.cursor() as cursor:
            cursor.execute("SELECT name FROM automations WHERE id = %s", (automation_id,))
            automation = cursor.fetchone()
            if not automation:
                return False
            cursor.execute(
                "UPDATE automations SET status = %s WHERE id = %s",
                (status, automation_id)
            )
            updated = cursor.rowcount > 0
        connection.commit()
        if updated:
            action = "Automation activated" if status == "Active" else "Automation deactivated"
            log_activity(action, f"{automation['name']} (ID {automation_id})")
        return updated
    except pymysql.MySQLError as error:
        if connection:
            connection.rollback()
        print(f"Could not update automation: {error}")
        return False
    finally:
        if connection:
            connection.close()


def delete_automation(automation_id):
    connection = None
    try:
        connection = get_connection()
        with connection.cursor() as cursor:
            cursor.execute("SELECT name FROM automations WHERE id = %s", (automation_id,))
            automation = cursor.fetchone()
            if not automation:
                return False
            cursor.execute("DELETE FROM automations WHERE id = %s", (automation_id,))
        connection.commit()
        log_activity("Automation deleted", f"{automation['name']} (ID {automation_id})")
        return True
    except pymysql.MySQLError as error:
        if connection:
            connection.rollback()
        print(f"Could not delete automation: {error}")
        return False
    finally:
        if connection:
            connection.close()
