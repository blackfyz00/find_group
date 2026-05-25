from sqlalchemy import String, Text, DateTime, func, ForeignKey, Numeric, Column, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime
from decimal import Decimal
from database import Base

class Room(Base):
    __tablename__ = "rooms"
    
    room_id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    currency: Mapped[str] = mapped_column(String(3), server_default="RUB")
    goal_amount = Column(Numeric(10, 2), default=50000.00)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        server_default=func.now()
    )
    invite_code: Mapped[str | None] = mapped_column(String(36), unique=True, nullable=True)
    image_url: str = 'https://cdn-icons-png.flaticon.com/512/11122/11122443.png'

    # Связи (опционально, для удобства)
    members = relationship("RoomMember", back_populates="room")
    contributions = relationship("Contribution", back_populates="room")

class RoomMember(Base):
    __tablename__ = "room_members"

    room_id: Mapped[int] = mapped_column(
        ForeignKey("rooms.room_id", ondelete="CASCADE"), 
        primary_key=True
    )
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.user_id", ondelete="CASCADE"), 
        primary_key=True
    )
    joined_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        server_default=func.now()
    )
    
    # Связи
    room = relationship("Room", back_populates="members")
    user = relationship("User", back_populates="memberships")

class User(Base):
    __tablename__ = "users"
    
    user_id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        server_default=func.now()
    )

    # Связи
    memberships = relationship("RoomMember", back_populates="user")
    contributions = relationship("Contribution", back_populates="payer")

# 2. Взносы (Деньги)
class Contribution(Base):
    __tablename__ = "contributions"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    room_id: Mapped[int] = mapped_column(ForeignKey("rooms.room_id", ondelete="CASCADE"))
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.user_id", ondelete="SET NULL"))
    
    # Кто оплатил (ссылка на пользователя)
    payer = relationship("User", back_populates="contributions")
    # Комната
    room = relationship("Room", back_populates="contributions")

    # Numeric(12, 2) — для точности в деньгах
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    
    # Категория траты (Продукты, ЖКХ и т.д.)
    category: Mapped[str | None] = mapped_column(String(50), nullable=True)
    
    # Комментарий
    comment: Mapped[str | None] = mapped_column(Text)

    # === НОВОЕ ПОЛЕ ===
    # Хранит список ID пользователей, за которых была сделана оплата.
    # Пример: [1, 5, 12]
    # Тип JSON работает в PostgreSQL и SQLite (3.9+).
    beneficiary_ids: Mapped[list | None] = mapped_column(JSON, nullable=True)
    
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        server_default=func.now()
    )

class Message(Base):
    __tablename__ = "messages"
    message_id: Mapped[int] = mapped_column(primary_key=True)
    room_id: Mapped[int] = mapped_column(ForeignKey("rooms.room_id", ondelete="CASCADE"))
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.user_id", ondelete="SET NULL"))
    content: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())