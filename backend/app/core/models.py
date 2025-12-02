"""
Pydantic models for request/response validation
"""
from pydantic import BaseModel, EmailStr
from typing import Optional, Dict, Any


# Auth Models
class SignUpRequest(BaseModel):
    email: EmailStr
    password: str
    business_name: str


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


# New Auth Models for API routes
class UserCreate(BaseModel):
    """Schema for user signup"""
    email: EmailStr
    password: str


class UserLogin(BaseModel):
    """Schema for user login"""
    email: EmailStr
    password: str


class UserOut(BaseModel):
    """Schema for user output"""
    id: str
    email: str


class SignInRequest(BaseModel):
    email: EmailStr
    password: str


class ResetPasswordRequest(BaseModel):
    email: EmailStr


class UpdateUserRequest(BaseModel):
    email: Optional[EmailStr] = None
    password: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class AuthResponse(BaseModel):
    token: str
    user: Dict[str, Any]


class UserResponse(BaseModel):
    id: str
    email: Optional[str] = None
    user_metadata: Optional[Dict[str, Any]] = None
    app_metadata: Optional[Dict[str, Any]] = None
    created_at: Optional[str] = None


class MessageResponse(BaseModel):
    message: str


# CRUD Resource Models - Clients
class ClientCreate(BaseModel):
    name: str
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    company: Optional[str] = None
    notes: Optional[str] = None


class ClientUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    company: Optional[str] = None
    notes: Optional[str] = None


class ClientOut(BaseModel):
    id: str
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    company: Optional[str] = None
    notes: Optional[str] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None


# CRUD Resource Models - Interactions
class InteractionCreate(BaseModel):
    client_id: str
    interaction_type: str  # call, email, meeting, note, etc.
    subject: Optional[str] = None
    notes: Optional[str] = None
    date: Optional[str] = None


class InteractionUpdate(BaseModel):
    interaction_type: Optional[str] = None
    subject: Optional[str] = None
    notes: Optional[str] = None
    date: Optional[str] = None


class InteractionOut(BaseModel):
    id: str
    client_id: str
    interaction_type: str
    subject: Optional[str] = None
    notes: Optional[str] = None
    date: Optional[str] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None


# CRUD Resource Models - Appointments
class AppointmentCreate(BaseModel):
    client_id: str
    title: str
    description: Optional[str] = None
    start_time: str
    end_time: Optional[str] = None
    location: Optional[str] = None
    status: Optional[str] = "scheduled"  # scheduled, confirmed, cancelled, completed


class AppointmentUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    start_time: Optional[str] = None
    end_time: Optional[str] = None
    location: Optional[str] = None
    status: Optional[str] = None


class AppointmentOut(BaseModel):
    id: str
    client_id: str
    title: str
    description: Optional[str] = None
    start_time: str
    end_time: Optional[str] = None
    location: Optional[str] = None
    status: str
    created_at: Optional[str] = None
    updated_at: Optional[str] = None


# CRUD Resource Models - Events (already have event logger, but we need CRUD for events table)
class EventCreate(BaseModel):
    user_id: Optional[str] = None
    action: str
    resource_type: str
    resource_id: Optional[str] = None
    details: Optional[Dict[str, Any]] = None
    status: Optional[str] = "success"
    error_message: Optional[str] = None


class EventUpdate(BaseModel):
    status: Optional[str] = None
    error_message: Optional[str] = None
    details: Optional[Dict[str, Any]] = None


class EventOut(BaseModel):
    id: str
    user_id: Optional[str] = None
    action: str
    resource_type: str
    resource_id: Optional[str] = None
    details: Optional[Dict[str, Any]] = None
    status: str
    error_message: Optional[str] = None
    created_at: Optional[str] = None


# CRUD Resource Models - Offers
class OfferCreate(BaseModel):
    client_id: str
    title: str
    description: Optional[str] = None
    amount: Optional[float] = None
    currency: Optional[str] = "USD"
    status: Optional[str] = "draft"  # draft, sent, accepted, rejected, expired
    valid_until: Optional[str] = None


class OfferUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    amount: Optional[float] = None
    currency: Optional[str] = None
    status: Optional[str] = None
    valid_until: Optional[str] = None


class OfferOut(BaseModel):
    id: str
    client_id: str
    title: str
    description: Optional[str] = None
    amount: Optional[float] = None
    currency: str
    status: str
    valid_until: Optional[str] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None


# CRUD Resource Models - Credentials
class CredentialCreate(BaseModel):
    name: str
    credential_type: str  # api_key, password, token, etc.
    username: Optional[str] = None
    password: Optional[str] = None
    api_key: Optional[str] = None
    token: Optional[str] = None
    url: Optional[str] = None
    notes: Optional[str] = None


class CredentialUpdate(BaseModel):
    name: Optional[str] = None
    credential_type: Optional[str] = None
    username: Optional[str] = None
    password: Optional[str] = None
    api_key: Optional[str] = None
    token: Optional[str] = None
    url: Optional[str] = None
    notes: Optional[str] = None


class CredentialOut(BaseModel):
    id: str
    name: str
    credential_type: str
    username: Optional[str] = None
    url: Optional[str] = None
    notes: Optional[str] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
    # Note: password, api_key, token are not returned for security


# Database Models
class DatabaseQueryRequest(BaseModel):
    table: str
    columns: Optional[str] = "*"
    filters: Optional[Dict[str, Any]] = None
    order_by: Optional[str] = None
    limit: Optional[int] = None
    offset: Optional[int] = None


class DatabaseInsertRequest(BaseModel):
    table: str
    data: Dict[str, Any] | list[Dict[str, Any]]


class DatabaseUpdateRequest(BaseModel):
    table: str
    data: Dict[str, Any]
    filters: Dict[str, Any]


class DatabaseDeleteRequest(BaseModel):
    table: str
    filters: Dict[str, Any]

