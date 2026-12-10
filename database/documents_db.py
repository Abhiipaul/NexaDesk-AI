"""Document metadata operations. Removing a record never deletes the original file."""

import pymysql

from database.activity_db import log_activity
from database.connection import get_connection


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
