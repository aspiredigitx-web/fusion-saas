"""
Minimal Authentication Routes
"""
from fastapi import APIRouter
from app.services.auth import auth_service
from app.core.models import SignUpRequest, LoginRequest, AuthResponse

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/signup", response_model=AuthResponse)
async def signup(request: SignUpRequest):
    """Sign up a new user."""
    result = await auth_service.sign_up(
        email=request.email,
        password=request.password,
        business_name=request.business_name
    )
    return AuthResponse(**result)


@router.post("/login", response_model=AuthResponse)
async def login(request: LoginRequest):
    """Login an existing user."""
    result = await auth_service.login(
        email=request.email,
        password=request.password
    )
    return AuthResponse(**result)
