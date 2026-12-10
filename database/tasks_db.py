"""Task database operations."""

import pymysql

from database.activity_db import log_activity
from database.connection import get_connection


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
