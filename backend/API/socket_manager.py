import jwt
import os
import socketio
from sqlalchemy import select
try:
    from backend.auth.database import SessionLocal
    from backend.auth.models import User
    from backend.auth.security import decode_access_token
    from backend.Executions.models import (EmployeeSimulationResult,SimulationExecution,)
    from backend.Requests.models import (RequestEmployee,SimulationRequest,)
    from backend.SMS.models import SimulatedSMS
    from backend.SMS.session_service import decode_sms_session_token
except ImportError:
    from ..auth.database import SessionLocal
    from ..auth.models import User
    from ..auth.security import decode_access_token
    from ..Executions.models import (EmployeeSimulationResult,SimulationExecution,)
    from ..Requests.models import (RequestEmployee,SimulationRequest,)
    from ..SMS.models import SimulatedSMS
    from ..SMS.session_service import decode_sms_session_token

redis_url = __import__("os").getenv(
    "REDIS_URL",
    "redis://localhost:6379/0"
)

manager = socketio.AsyncRedisManager(redis_url)
sio = socketio.AsyncServer(
    async_mode="asgi",
    client_manager=manager,
    cors_allowed_origins=[],  
)

@sio.event
async def connect(sid, environ, auth):
    """
    Authenticate Socket.IO connections using the existing JWT.
    """
    if not isinstance(auth, dict):
        return False
    token = auth.get("token")
    if not token or not isinstance(token, str):
        return False
    payload = decode_sms_session_token(token)
    if payload is None:
        return False
    db = SessionLocal()
    try:
        result = db.scalar(
            select(EmployeeSimulationResult).where(
                EmployeeSimulationResult.result_id == payload["result_id"],
                EmployeeSimulationResult.employee_id == payload["sub"],
                EmployeeSimulationResult.execution_id == payload["execution_id"],
            )
        )
        if result is None:
            return False
        execution = db.get(
            SimulationExecution,
            result.execution_id,
        )
        employee = db.get(
            RequestEmployee,
            result.employee_id,
        )
        if execution is None or employee is None:
            return False
        request = db.get(
            SimulationRequest,
            execution.request_id,
        )
        if request is None:
            return False
        if request.status != "APPROVED":
            return False
        if not request.authorization_confirmed:
            return False
        if execution.execution_mode not in ("ASSESSMENT", "ADAPTIVE"):
            return False
        if execution.status not in ("QUEUED", "RUNNING", "COMPLETED"):
            return False
        if result.status not in ("QUEUED", "RUNNING", "COMPLETED"):
            return False
        sms = db.scalar(
            select(SimulatedSMS).where(
                SimulatedSMS.result_id == result.result_id
            )
        )
        if sms is None:
            return False
        room = f"employee:{result.result_id}"
        await sio.save_session(
            sid,
            {
                "employee_id": employee.id,
                "result_id": result.result_id,
                "execution_id": execution.execution_id,
                "room": room,
            },
        )
        await sio.enter_room(sid, room)
        return True
    except Exception:
        return False
    finally:
        db.close()

@sio.event
async def disconnect(sid, reason=None):
    pass