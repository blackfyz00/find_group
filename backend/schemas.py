from pydantic import BaseModel, Field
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

    class Config:
        from_attributes = True

class UserCreate(BaseModel):
    email: str
    password: str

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