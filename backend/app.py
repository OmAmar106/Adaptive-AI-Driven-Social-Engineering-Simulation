from contextlib import asynccontextmanager
import os
from fastapi import FastAPI
import socketio
try:
    from .auth.database import init_db
    from .Employees.models import CompanyEmployee
    from .auth.router import router as auth_router
    from .Requests.router import router as requests_router
    from .Redis.redis_client import redis_client
    from .admin.router import router as admin_router
    from .Executions.models import SimulationExecution, EmployeeSimulationResult
    from .Executions.router import router as executions_router
    from .Email.router import router as tracking_router
    from .Email.open_tracking import router as open_tracking_router
    from .Email.reply_tracking import router as reply_tracking_router
    from .Executions.employee_router import router as employee_router
    from .Employees.router import router as employees_router
    from .SMS.router import router as sms_router
    from .TextBee.router import router as textbee_router
    from .API.socket_manager import sio
except ImportError:
    from backend.auth.database import init_db
    from backend.Employees.models import CompanyEmployee
    from backend.auth.router import router as auth_router
    from backend.Requests.router import router as requests_router
    from backend.Redis.redis_client import redis_client
    from backend.admin.router import router as admin_router
    from backend.Executions.models import SimulationExecution, EmployeeSimulationResult
    from backend.Executions.router import router as executions_router
    from backend.Email.router import router as tracking_router
    from backend.Email.open_tracking import router as open_tracking_router
    from backend.Email.reply_tracking import router as reply_tracking_router
    from backend.Executions.employee_router import router as employee_router
    from backend.Employees.router import router as employees_router
    from backend.SMS.router import router as sms_router
    from backend.TextBee.router import router as textbee_router
    from backend.API.socket_manager import sio

@asynccontextmanager
async def lifespan(app: FastAPI):
    if os.getenv("DOCS_ONLY", "").lower() in {"1", "true", "yes"}:
        yield
        return
    init_db()
    await redis_client.connect()
    app.state.redis = redis_client.get_client()
    yield
    await redis_client.close()


app = FastAPI(title="Adaptive AI-Driven Social Engineering Simulation", lifespan=lifespan)
app.include_router(auth_router)
app.include_router(requests_router)
app.include_router(admin_router)
app.include_router(executions_router)
app.include_router(tracking_router)
app.include_router(open_tracking_router)
app.include_router(reply_tracking_router)
app.include_router(employee_router)
app.include_router(employees_router)
app.include_router(sms_router)
app.include_router(textbee_router)
socket_app=socketio.ASGIApp(
    sio,
    other_asgi_app=app,
)
