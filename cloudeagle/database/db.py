import sqlite3
import json
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "integrations.db"


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database():
    with get_connection() as connection:
        connection.executescript("""
        CREATE TABLE IF NOT EXISTS integrations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            integration_name TEXT NOT NULL,
            documentation_url TEXT NOT NULL,
            api_version TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            validation_status TEXT DEFAULT 'Pending'
        );

        CREATE TABLE IF NOT EXISTS generated_code (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            integration_id INTEGER NOT NULL,
            code TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (integration_id) REFERENCES integrations(id)
        );

        CREATE TABLE IF NOT EXISTS validation_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            integration_id INTEGER NOT NULL,
            validation_status TEXT NOT NULL,
            details TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (integration_id) REFERENCES integrations(id)
        );

        CREATE TABLE IF NOT EXISTS execution_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            integration_id INTEGER NOT NULL,
            operation TEXT NOT NULL,
            execution_status TEXT NOT NULL,
            response TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (integration_id) REFERENCES integrations(id)
        );
        """)


def save_integration(name, documentation_url, api_version, code):
    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO integrations
            (integration_name, documentation_url, api_version)
            VALUES (?, ?, ?)
            """,
            (name, documentation_url, api_version)
        )

        integration_id = cursor.lastrowid

        connection.execute(
            """
            INSERT INTO generated_code (integration_id, code)
            VALUES (?, ?)
            """,
            (integration_id, code)
        )

        return integration_id


def save_validation(integration_id, status, details):
    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO validation_results
            (integration_id, validation_status, details)
            VALUES (?, ?, ?)
            """,
            (integration_id, status, json.dumps(details))
        )

        connection.execute(
            """
            UPDATE integrations
            SET validation_status = ?
            WHERE id = ?
            """,
            (status, integration_id)
        )


def save_execution(integration_id, operation, status, response):
    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO execution_history
            (integration_id, operation, execution_status, response)
            VALUES (?, ?, ?, ?)
            """,
            (integration_id, operation, status, json.dumps(response))
        )


def get_integrations():
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT * FROM integrations
            ORDER BY id DESC
            """
        ).fetchall()

        return [dict(row) for row in rows]


def get_generated_code(integration_id):
    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT code FROM generated_code
            WHERE integration_id = ?
            ORDER BY id DESC LIMIT 1
            """,
            (integration_id,)
        ).fetchone()

        return row["code"] if row else None


def get_execution_history(integration_id):
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT * FROM execution_history
            WHERE integration_id = ?
            ORDER BY id DESC
            """,
            (integration_id,)
        ).fetchall()

        return [dict(row) for row in rows]
