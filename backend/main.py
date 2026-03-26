from typing import List
from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi.middleware.cors import CORSMiddleware
from models import Room, RoomMember, Contribution, Message, User
from schemas import RoomOut, RoomDetailOut
from database import get_db
from auth import router as auth_router, get_current_user

app = FastAPI()

app.include_router(auth_router, tags=["Authentication"])

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/users/{user_id}/rooms", response_model=List[RoomOut])
async def get_user_rooms(
    user_id: int, 
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user) # 1. Исправлено: get_current_user
):
    # 2. ПРОВЕРКА БЕЗОПАСНОСТИ: Пользователь может смотреть только свои комнаты
    if current_user.user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="Вы не можете просматривать комнаты другого пользователя"
        )
    
    query = (
        select(Room)
        .join(RoomMember, Room.room_id == RoomMember.room_id)
        .where(RoomMember.user_id == user_id)
    )
    
    result = await db.execute(query)
    rooms = result.scalars().all()
    
    return rooms # Пустой список [] вернется автоматически, если rooms пуст, explicit check не обязателен

@app.get("/rooms/{room_id}", response_model=RoomDetailOut)
async def get_room_detail(
    room_id: int, 
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # 1. Получаем комнату
    room = await db.get(Room, room_id)
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    
    # Проверить, является ли текущий пользователь участником этой комнаты.
    membership_query = select(RoomMember).where(
        (RoomMember.room_id == room_id) & (RoomMember.user_id == current_user.user_id)
    )
    membership_result = await db.execute(membership_query)
    if not membership_result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="У вас нет доступа к этой комнате"
        )

    # 2. Считаем сумму взносов
    sum_query = select(func.sum(Contribution.amount)).where(Contribution.room_id == room_id)
    sum_res = await db.execute(sum_query)
    total_budget = sum_res.scalar() or 0
    
    # 3. Получаем сообщения
    msg_query = (
        select(Message, User.username)
        .outerjoin(User, Message.user_id == User.user_id)
        .where(Message.room_id == room_id)
        .order_by(Message.created_at.desc())
        .limit(10)
    )
    msg_res = await db.execute(msg_query)
    
    messages_data = []
    for msg, uname in msg_res.all():
        msg_dict = {
            "message_id": msg.message_id,
            "content": msg.content,
            "user_id": msg.user_id,
            "created_at": msg.created_at.isoformat(),
            "username": uname or "Удаленный пользователь"
        }
        messages_data.append(msg_dict)

    return {
        "room_id": room.room_id,
        "name": room.name,
        "description": room.description,
        "currency": room.currency,
        "goal_amount": room.goal_amount,
        "current_budget": total_budget,
        "messages": messages_data
    }
    