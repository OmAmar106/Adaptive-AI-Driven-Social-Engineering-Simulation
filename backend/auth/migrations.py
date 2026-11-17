import sqlite3
from backend.auth.database import DATABASE_URL
def migrate_execution_channel():
    database_path = DATABASE_URL.replace("sqlite:///", "")
    connection = sqlite3.connect(database_path)
    try:
        columns = {
            row[1]
            for row in connection.execute(
                "PRAGMA table_info(simulation_executions)"
            ).fetchall()
        }
        if "channel" not in columns:
            connection.execute(
                """
                ALTER TABLE simulation_executions
                ADD COLUMN channel VARCHAR(20)
                NOT NULL DEFAULT 'EMAIL'
                """
            )
            connection.commit()
            print("Migration successful: added execution channel.")
        else:
            print("Migration skipped: channel column already exists.")
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()

if __name__ == "__main__":
    migrate_execution_channel()