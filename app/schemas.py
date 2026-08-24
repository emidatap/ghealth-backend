from pydantic import BaseModel, EmailStr, Field, ConfigDict
from typing import Optional
from datetime import datetime
from app.models import AdStatus

class UserBase(BaseModel):
    email: EmailStr
    username: str = Field(..., min_length=3)
    full_name: Optional[str] = None

class UserCreate(UserBase):
    password: str = Field(..., min_length=8)

class UserResponse(UserBase):
    id: int
    is_active: bool
    is_admin: bool
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

class AdBase(BaseModel):
    title: str = Field(..., min_length=5)
    description: Optional[str] = None
    price: float = Field(..., gt=0)
    currency: str = "USD"
    category: str = Field(..., min_length=2)

class AdCreate(AdBase):
    pass

class AdResponse(AdBase):
    id: int
    status: AdStatus
    views: int
    clicks: int
    owner_id: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
