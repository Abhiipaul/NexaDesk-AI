"""Automation record operations (status management only - no execution engine yet)."""

import pymysql

from database.activity_db import log_activity
from database.connection import get_connection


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
