"""Run once (or any time): python setup_database.py
Tests the MySQL connection and creates any missing tables. Existing data is never touched."""

from database import test_connection, create_tables, get_dashboard_stats

if (test_connection()):
    create_tables()
    print("Dashboard statistics:", get_dashboard_stats())
