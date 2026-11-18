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
    if "channel_selection_reason" not in execution_columns:
        with engine.begin() as connection:
            connection.execute(text("ALTER TABLE simulation_executions ADD COLUMN channel_selection_reason VARCHAR(500)"))
    result_columns = {column["name"] for column in inspect(engine).get_columns("employee_simulation_results")}
    with engine.begin() as connection:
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


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
