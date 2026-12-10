"""Dashboard statistics."""

import pymysql

from database.connection import get_connection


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
