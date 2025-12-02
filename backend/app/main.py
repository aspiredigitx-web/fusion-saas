"""
FastAPI application with all routes and middleware
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes.health import router as health_router
from app.routes.auth import router as auth_router
from app.routes.database import router as database_router
from app.routes.clients import router as clients_router
from app.routes.interactions import router as interactions_router
from app.routes.orchestrator import router as orchestrator_router
from app.routes.followups import router as followups_router
from app.routes.lead_intel import router as lead_intel_router
from app.routes.twilio_webhook import router as twilio_webhook_router
from app.core.exceptions import (
    validation_exception_handler,
    http_exception_handler,
    general_exception_handler
)
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

app = FastAPI(
    title="Backend API",
    description="Full backend spine with Supabase Auth + CRUD operations",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add exception handlers
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(StarletteHTTPException, http_exception_handler)
app.add_exception_handler(Exception, general_exception_handler)

# Include routers under /api
app.include_router(health_router, prefix="/api")
app.include_router(auth_router, prefix="/auth")
app.include_router(database_router, prefix="/api")
app.include_router(clients_router, prefix="/api")
app.include_router(interactions_router, prefix="/api")
app.include_router(orchestrator_router, prefix="/api")
app.include_router(followups_router, prefix="/api")
app.include_router(lead_intel_router, prefix="/api")
app.include_router(twilio_webhook_router, prefix="/api")


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Backend API",
        "version": "1.0.0",
        "docs": "/docs"
    }
