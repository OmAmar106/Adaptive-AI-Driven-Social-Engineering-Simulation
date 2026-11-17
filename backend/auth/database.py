import os
from pathlib import Path

from sqlalchemy import create_engine, event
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
    from backend.WhatsApp.models import WhatsAppConversation, WhatsAppMessage
    from backend.TextBee.models import TextBeeConversation, TextBeeMessage, TextBeeWebhookDelivery

    Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
