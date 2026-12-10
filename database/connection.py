"""MySQL connection helpers. Credentials are read from the root .env file."""

import os
from pathlib import Path

import pymysql
from dotenv import load_dotenv

# Load the .env that lives in the project root (one level above this package).
load_dotenv(Path(__file__).resolve().parent.parent / ".env")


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
