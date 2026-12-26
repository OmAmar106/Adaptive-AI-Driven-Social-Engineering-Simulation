import os
from pathlib import Path

from sqlalchemy import create_engine, event, inspect, text
from sqlalchemy.orm import DeclarativeBase, sessionmaker

DATABASE_URL = f"sqlite:///{Path(__file__).resolve().parent.parent / 'auth.db'}"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
)
@event.listens_for(engine, "connect")
def enable_sqlite_foreign_keys(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    pass


def init_db() -> None:
    from .models import User
    from backend.Employees.models import CompanyEmployee
    from backend.Requests.models import (SimulationRequest, RequestEmployee,)
    from backend.Executions.models import (SimulationExecution, EmployeeSimulationResult, EmailTracking, EmployeeBehaviorEvent)
    from backend.SMS.models import SimulatedSMS, SMSInvitation
    from backend.TextBee.models import TextBeeConversation, TextBeeMessage, TextBeeWebhookDelivery

    Base.metadata.create_all(bind=engine)
    columns = {column["name"] for column in inspect(engine).get_columns("request_employees")}
    if "description" not in columns:
        with engine.begin() as connection:
            connection.execute(text("ALTER TABLE request_employees ADD COLUMN description TEXT"))
    execution_columns = {column["name"] for column in inspect(engine).get_columns("simulation_executions")}
    if "channel" not in execution_columns:
        with engine.begin() as connection:
            connection.execute(text("ALTER TABLE simulation_executions ADD COLUMN channel VARCHAR(20) NOT NULL DEFAULT 'EMAIL'"))
    if "channel_selection_reason" not in execution_columns:
        with engine.begin() as connection:
            connection.execute(text("ALTER TABLE simulation_executions ADD COLUMN channel_selection_reason VARCHAR(500)"))
    result_columns = {column["name"] for column in inspect(engine).get_columns("employee_simulation_results")}
    with engine.begin() as connection:
        if "email_image_loaded_at" not in result_columns:
            connection.execute(text(
                "ALTER TABLE employee_simulation_results ADD COLUMN email_image_loaded_at DATETIME"
            ))
        if "email_replied" not in result_columns:
            connection.execute(text(
                "ALTER TABLE employee_simulation_results "
                "ADD COLUMN email_replied BOOLEAN NOT NULL DEFAULT 0"
            ))
        if "replied_at" not in result_columns:
            connection.execute(text(
                "ALTER TABLE employee_simulation_results "
                "ADD COLUMN replied_at DATETIME"
            ))
        connection.execute(text("""
            UPDATE employee_simulation_results AS r
            SET outcome = CASE
                WHEN simulated_data_submitted = 1 THEN 'CRITICAL'
                WHEN link_clicked = 1 OR email_replied = 1 THEN 'HIGH'
                WHEN reported_phishing = 1 THEN 'POSITIVE'
                WHEN email_opened = 1 OR EXISTS (
                    SELECT 1 FROM simulated_sms AS s
                    WHERE s.result_id = r.result_id AND s.viewed_at IS NOT NULL
                ) THEN 'LOW'
                WHEN email_delivered = 1 OR EXISTS (
                    SELECT 1 FROM simulated_sms AS s
                    WHERE s.result_id = r.result_id AND s.delivered_at IS NOT NULL
                ) THEN 'BASELINE'
                ELSE 'PENDING'
            END
            WHERE outcome IN ('PENDING', 'OPENED', 'CLICKED', 'SUBMITTED', 'REPORTED', 'REPLIED')
        """))


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
