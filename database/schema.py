"""Creates the NexaDesk tables (CREATE TABLE IF NOT EXISTS - never drops data)."""

import pymysql

from database.connection import get_connection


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
