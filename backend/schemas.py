from pydantic import BaseModel, Field, validator
from datetime import datetime
from typing import List, Optional
from decimal import Decimal

class RoomOut(BaseModel):
    room_id: int
    name: str
    description: Optional[str]
    currency: str
    created_at: datetime
    image_url: Optional[str] = 'https://hdpic.club/uploads/posts/2021-12/1640345203_4-hdpic-club-p-samolet-letit-vektor-foto-7.jpg'
    invite_code: Optional[str] = None 
    
    class Config:
        from_attributes = True

class RoomJoinByCode(BaseModel):
    invite_code: str

class UserCreate(BaseModel):
    email: str
    password: str

class UserRegister(BaseModel):
    username: str
    email: str
    password: str
    
    @validator('username')
    def username_alphanumeric(cls, v):
        if not v.isalnum():
            raise ValueError('Имя пользователя должно содержать только буквы и цифры')
        if len(v) < 3 or len(v) > 50:
            raise ValueError('Длина имени пользователя от 3 до 50 символов')
        return v
    
    @validator('password')
    def password_strength(cls, v):
        if len(v) < 6:
            raise ValueError('Пароль должен быть не менее 6 символов')
        return v

class MessageOut(BaseModel):
    message_id: int
    content: str
    user_id: Optional[int]
    username: Optional[str] = 'somebody'
    created_at: datetime

    class Config:
        from_attributes = True

class RoomDetailOut(BaseModel):
    room_id: int
    name: str
    description: Optional[str]
    currency: str
    goal_amount: Decimal = Field(default=Decimal("50000.00")) 
    current_budget: Decimal = Field(default=Decimal("0.00"))
    # Список сообщений
    messages: List[MessageOut] = []

    class Config:
        from_attributes = True

class MessageCreate(BaseModel):
    content: str

class ContributionCreate(BaseModel):
    category: str
    amount: float
    comment: Optional[str] = None
    payer_id: int       # Кто оплатил (ID пользователя)
    beneficiary_ids: List[int] # За кого (список ID пользователей)

class RoomCreate(BaseModel):
    name: str
    description: Optional[str] = None
    currency: str = "RUB"
    goal_amount: Decimal = Field(default=Decimal("50000.00"))
    
    @validator('name')
    def name_not_empty(cls, v):
        if not v.strip():
            raise ValueError('Название комнаты не может быть пустым')
        if len(v) > 100:
            raise ValueError('Название слишком длинное')
        return v.strip()

class RoomJoinByCode(BaseModel):
    invite_code: str