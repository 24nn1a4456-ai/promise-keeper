
from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy import inspect, text

from app.database import engine, Base
from app import models
from app.routes import ai_support
from app.routes import (
    customers,
    orders,
    refunds,
    tickets,
    commitments,
    resolutions,
    audit,
    promise_memory,
    promise_tracking,
)

from app.services.hindsight_service import close_hindsight_client
from app.services.promise_db import initialize_database as initialize_promise_db
from app.services.promise_hindsight_service import close_promise_hindsight_client


@asynccontextmanager
async def lifespan(app: FastAPI):

    # Create database tables after loading models
    Base.metadata.create_all(bind=engine)
    initialize_promise_db()

    yield

    # Close Hindsight clients on shutdown
    close_hindsight_client()
    close_promise_hindsight_client()

    # Dispose database connection pool
    engine.dispose()


app = FastAPI(
    title="PromiseKeeper AI",
    description=(
        "AI-powered customer support platform "
        "with customer memory and commitment verification."
    ),
    version="1.0.0",
    lifespan=lifespan
)


@app.get("/", tags=["General"])
def home():
    return {
        "message": "PromiseKeeper AI Backend Running",
        "status": "success"
    }


@app.get("/health", tags=["General"])
def health():
    return {
        "status": "healthy",
        "application": "PromiseKeeper AI"
    }


@app.get("/health/database", tags=["Database"])
def database_health():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "status": "connected",
            "database": "available"
        }

    except Exception as error:
        return {
            "status": "error",
            "database": "unavailable",
            "detail": str(error)
        }


@app.get("/database/tables", tags=["Database"])
def database_tables():
    inspector = inspect(engine)
    tables = inspector.get_table_names()

    return {
        "tables": tables,
        "total_tables": len(tables)
    }


# Register API routers

app.include_router(
    customers.router,
    prefix="/api/customers",
    tags=["Customers"]
)

app.include_router(
    orders.router,
    prefix="/api/orders",
    tags=["Orders"]
)

app.include_router(
    refunds.router,
    prefix="/api/refunds",
    tags=["Refunds"]
)

app.include_router(
    tickets.router,
    prefix="/api/tickets",
    tags=["Tickets"]
)

app.include_router(
    commitments.router,
    prefix="/api/commitments",
    tags=["Commitments"]
)

app.include_router(
    resolutions.router,
    prefix="/api/resolutions",
    tags=["Resolutions"]
)

app.include_router(
    audit.router,
    prefix="/api/audit",
    tags=["Audit Trail"]
)
app.include_router(
    ai_support.router,
    prefix="/api/ai",
    tags=["AI Support"]
)
app.include_router(
    promise_memory.router,
    tags=["Promise Memory"]
)
app.include_router(
    promise_tracking.router,
    tags=["Promise Tracking"]
)