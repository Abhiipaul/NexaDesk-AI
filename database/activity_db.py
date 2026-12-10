"""Activity log: write and read history records."""

import pymysql

from database.connection import get_connection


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
