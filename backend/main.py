from typing import List
import uuid
from fastapi import FastAPI, Depends, HTTPException, status, WebSocket
from sqlalchemy import select, func, desc
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi.middleware.cors import CORSMiddleware
from models import Room, RoomMember, Contribution, Message, User
from schemas import RoomOut, RoomDetailOut, MessageOut, MessageCreate, ContributionCreate, RoomCreate, RoomJoinByCode   
from database import get_db
from auth import router as auth_router, get_current_user
from connectionManager import ConnectionManager
from decimal import Decimal


app = FastAPI()
manager = ConnectionManager()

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

@app.websocket("/ws/rooms/{room_id}")
async def websocket_endpoint(websocket: WebSocket, room_id: int):
    await manager.connect(websocket, room_id)
    try:
        while True:
            # Ожидаем данных, чтобы поддерживать соединение живым
            await websocket.receive_text()
    except:
        manager.disconnect(websocket, room_id)

@app.post("/rooms/{room_id}/messages", response_model=MessageOut) # Используем вашу схему
async def create_message(
    room_id: int, 
    payload: MessageCreate, # Используем новую схему для входящего текста
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # 1. Сохраняем в базу
    new_msg = Message(
        content=payload.content,
        room_id=room_id,
        user_id=current_user.user_id
    )
    db.add(new_msg)
    await db.commit()
    await db.refresh(new_msg)

    # 2. Формируем данные по структуре MessageOut
    socket_data = {
        "message_id": new_msg.message_id,
        "content": new_msg.content,
        "user_id": new_msg.user_id,
        "username": current_user.username,
        "created_at": new_msg.created_at.isoformat() # Превращаем дату в строку для JSON
    }

    # 3. Рассылаем через сокет
    await manager.broadcast_to_room(room_id, socket_data)

    return socket_data

@app.get("/rooms/{room_id}/breakdown")
async def get_room_breakdown(
    room_id: int, 
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # 1. Проверка прав доступа
    membership = await db.execute(
        select(RoomMember).where(
            (RoomMember.room_id == room_id) & 
            (RoomMember.user_id == current_user.user_id)
        )
    )
    if not membership.scalar_one_or_none():
        raise HTTPException(status_code=403, detail="Нет доступа к этой комнате")

    # 2. Получаем инфо о комнате (для лимита и валюты)
    room = await db.get(Room, room_id)
    if not room:
        raise HTTPException(status_code=404, detail="Комната не найдена")

    # 3. Агрегирующий запрос: Сумма взносов, кол-во транзакций, последний взнос по каждому участнику
    # JOIN с User нужен, чтобы сразу получить username
    query = (
        select(
            User.user_id,
            User.username,
            func.sum(Contribution.amount).label('total_amount'),
            func.count(Contribution.id).label('tx_count'),
            func.max(Contribution.created_at).label('last_tx')
        )
        .join(Contribution, Contribution.user_id == User.user_id)
        .where(Contribution.room_id == room_id)
        .group_by(User.user_id, User.username)
        .order_by(desc('total_amount'))
    )
    
    result = await db.execute(query)
    rows = result.all()

    # 4. Считаем общую сумму для процентов
    # Можно взять из sum(row.total_amount), но надежнее сделать отдельный быстрый запрос или посчитать в Python
    total_current = sum(float(r.total_amount or 0) for r in rows)
    
    # Палитра цветов (можно вынести в константу)
    colors = [
        "#3b82f6", "#10b981", "#f59e0b", "#ef4444", 
        "#8b5cf6", "#ec4899", "#06b6d4", "#84cc16"
    ]

    contributions = []
    for idx, row in enumerate(rows):
        amount = float(row.total_amount or 0)
        # Защита от деления на ноль
        percentage = (amount / total_current * 100) if total_current > 0 else 0
        
        contributions.append({
            "id": str(row.user_id),
            "participant_id": row.user_id,
            "participant_name": row.username,
            "participant_avatar": None, # В вашей БД нет аватаров, пока None
            "amount": amount,
            "percentage": round(percentage, 2),
            "transactions_count": row.tx_count,
            "last_contribution": row.last_tx.isoformat() if row.last_tx else None,
            "color": colors[idx % len(colors)]
        })
        
    all_contributions = await db.execute(
        select(Contribution).where(Contribution.room_id == room_id)
        )

    return {
        "budget": {
            "current": total_current,
            "limit": float(room.goal_amount or 0),
            "currency": room.currency
        },
        "contributions": contributions,
        "raw_contributions": all_contributions.scalars().all()
    }

@app.post("/rooms/{room_id}/budget/contributions", status_code=status.HTTP_201_CREATED)
async def create_contribution(
    room_id: int,
    payload: ContributionCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # 1. Проверка доступа: текущий юзер должен быть в комнате
    membership = await db.execute(
        select(RoomMember).where(
            (RoomMember.room_id == room_id) & 
            (RoomMember.user_id == current_user.user_id)
        )
    )
    if not membership.scalar_one_or_none():
        raise HTTPException(
            status_code=403, 
            detail="Нет доступа к этой комнате"
        )

    # 2. Создание одной записи
    # Так как модель поддерживает JSON beneficiary_ids, записываем всё как есть
    new_contribution = Contribution(
        room_id=room_id,
        user_id=payload.payer_id,      
        amount=payload.amount,       
        category=payload.category,
        comment=payload.comment,
        beneficiary_ids=payload.beneficiary_ids 
    )

    try:
        db.add(new_contribution)
        await db.commit()
        await db.refresh(new_contribution)
        
        return {
            "id": new_contribution.id,
            "status": "created",
            "payer_id": new_contribution.user_id,
            "amount": float(new_contribution.amount)
        }
    except Exception as e:
        await db.rollback()
        print(f"Error saving contribution: {e}")
        raise HTTPException(status_code=500, detail="Ошибка при сохранении в базу")

@app.post("/rooms", response_model=RoomOut, status_code=status.HTTP_201_CREATED)
async def create_room(
    payload: RoomCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Генерация invite_code
    invite_code = str(uuid.uuid4())[:8].upper()

    # Дефолтное изображение
    default_image = "https://hdpic.club/uploads/posts/2021-12/1640345203_4-hdpic-club-p-samolet-letit-vektor-foto-7.jpg"

    new_room = Room(
        name=payload.name,
        description=payload.description,
        currency=payload.currency,
        goal_amount=payload.goal_amount,
        invite_code=invite_code,
        image_url=default_image   # ← исправлено
    )
    
    db.add(new_room)
    await db.flush()

    # Добавляем создателя в комнату
    membership = RoomMember(
        room_id=new_room.room_id,
        user_id=current_user.user_id
    )
    db.add(membership)
    
    await db.commit()
    await db.refresh(new_room)
    
    return new_room

@app.post("/rooms/join", response_model=RoomOut)
async def join_room_by_code(
    join_data: RoomJoinByCode,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Ищем комнату по invite_code
    room = await db.scalar(
        select(Room).where(Room.invite_code == join_data.invite_code)
    )
    
    if not room:
        raise HTTPException(404, "Приглашение недействительно или устарело")

    # Проверяем, не состоит ли пользователь уже в комнате
    existing = await db.scalar(
        select(RoomMember)
        .where(RoomMember.room_id == room.room_id, 
               RoomMember.user_id == current_user.user_id)
    )
    if existing:
        return room  # уже участник — просто возвращаем комнату

    # Добавляем участника
    new_member = RoomMember(
        room_id=room.room_id,
        user_id=current_user.user_id
    )
    db.add(new_member)
    await db.commit()

    await db.refresh(room)
    return room