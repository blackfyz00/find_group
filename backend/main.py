from typing import List
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy import select, func # func понадобится для агрегации бюджета
from sqlalchemy.ext.asyncio import AsyncSession
from models import Room, RoomMember, Contribution, Message, User
from schemas import RoomOut, RoomDetailOut

from db import get_db

app = FastAPI()

@app.get("/users/{user_id}/rooms", response_model=List[RoomOut])
async def get_user_rooms(user_id: int, db: AsyncSession = Depends(get_db)):
    query = (
        select(Room)
        .join(RoomMember, Room.id == RoomMember.room_id)
        .where(RoomMember.user_id == user_id)
    )
    
    result = await db.execute(query)
    rooms = result.scalars().all()
    
    if not rooms:
        return []
    
    return rooms

@app.get("/rooms/{room_id}", response_model=RoomDetailOut)
async def get_room_detail(room_id: int, db: AsyncSession = Depends(get_db)):
    # 1. Получаем комнату и сразу проверяем на существование
    room = await db.get(Room, room_id)
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    
    # 2. Считаем сумму взносов
    sum_query = select(func.sum(Contribution.amount)).where(Contribution.room_id == room_id)
    sum_res = await db.execute(sum_query)
    total_budget = sum_res.scalar() or 0
    
    # 3. Получаем сообщения вместе с именами юзеров
    msg_query = (
        select(Message, User.username)
        .outerjoin(User, Message.user_id == User.id)
        .where(Message.room_id == room_id)
        .order_by(Message.created_at.desc())
        .limit(10)
    )
    msg_res = await db.execute(msg_query)
    
    messages_data = []
    for msg, uname in msg_res.all():
        msg_dict = {
            "id": msg.id,
            "content": msg.content,
            "user_id": msg.user_id,
            "created_at": msg.created_at,
            "username": uname or "Удаленный пользователь"
        }
        messages_data.append(msg_dict)

    return {
        "id": room.id,
        "name": room.name,
        "description": room.description,
        "currency": room.currency,
        "goal_amount": room.goal_amount,
        "current_budget": total_budget,
        "messages": messages_data
    }
