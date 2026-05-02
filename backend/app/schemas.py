from pydantic import BaseModel, EmailStr, constr
from typing import Optional
from datetime import datetime

# ---------- User Schemas ----------
class UserCreate(BaseModel):
    email: EmailStr
    password: constr(min_length=8, max_length=100)
    full_name: Optional[constr(max_length=100)] = None
    referral_code: Optional[str] = None

class UserOut(BaseModel):
    id: int
    email: EmailStr
    full_name: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True

class UserLogin(BaseModel):
    email: EmailStr
    password: str

# ---------- Token Schemas ----------
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class TokenData(BaseModel):
    user_id: int
    email: Optional[EmailStr] = None

# ---------- Challenge Schemas ----------
class ChallengeOut(BaseModel):
    id: int
    title: str
    description: Optional[str]
    category: str
    difficulty: str
    is_daily: bool
    completed: bool = False  # NEW

    class Config:
        from_attributes = True

class ChallengeProgressOut(BaseModel):
    id: int
    user_id: int
    challenge_id: int
    status: str
    completed_at: Optional[datetime]

    class Config:
        from_attributes = True

# ---------- Referral Schemas ----------
class ReferralCreate(BaseModel):
    referrer_id: int

class ReferralOut(BaseModel):
    id: int
    referral_code: str
    status: str

    class Config:
        from_attributes = True

# ---------- Generic Response ----------
class Message(BaseModel):
    detail: str
