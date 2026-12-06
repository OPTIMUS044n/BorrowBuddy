from pydantic import BaseModel
from typing import Optional


# Registration Schema
class UserCreate(BaseModel):
    name: str
    email: str
    password: str


# Login Schema
class UserLogin(BaseModel):
    email: str
    password: str


# User Response Schema
class UserResponse(BaseModel):
    id: int
    name: str
    email: str

    class Config:
        from_attributes = True


# Token Schema
class Token(BaseModel):
    access_token: str
    token_type: str

    # Item Creation Schema
class ItemCreate(BaseModel):
    name: str
    description: str
    category: str


# Item Update Schema
class ItemUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None


# Item Response Schema
class ItemResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    category: Optional[str]
    availability: str
    owner_id: int

    class Config:
        from_attributes = True
    
class BorrowDecision(BaseModel):
    status: str