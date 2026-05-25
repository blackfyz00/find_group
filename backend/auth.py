from fastapi import Depends, HTTPException, status
from datetime import datetime, timedelta, timezone
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from sqlalchemy import select, insert
import os
from sqlalchemy.ext.asyncio import AsyncSession

# Импорты из вашего проекта (убедитесь, что пути верные)
from database import get_db 
import models
from pathlib import Path
from dotenv import load_dotenv
from passlib.context import CryptContext
from fastapi import APIRouter
router = APIRouter()
import schemas

env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=env_path)

# Теперь вытягиваем переменные в константы
SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM", "HS256")
ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "").split(",")
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

async def get_current_user(
    token: str = Depends(oauth2_scheme), 
    db: AsyncSession = Depends(get_db) # Лучше импортировать саму функцию get_db
):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Не удалось подтвердить личность",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        
        email: str = payload.get("sub") # 'sub' - стандартное поле для имени пользователя/email
        
        if email is None:
            raise credentials_exception
            
    except JWTError:
        # Если токен подделан, просрочен или поврежден
        raise credentials_exception

    query = select(models.User).where(models.User.email == email)
    result = await db.execute(query)
    user = result.scalar_one_or_none()

    if user is None:
        raise credentials_exception
        
    return user

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=540)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

@router.post("/login")
async def login(
    user_data: schemas.UserCreate,
    db: AsyncSession = Depends(get_db)
):
    query = select(models.User).where(models.User.email == user_data.email)
    result = await db.execute(query)
    user = result.scalar_one_or_none()
    
    if not user or not verify_password(user_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный email или пароль"
        )
    
    access_token = create_access_token(data={"sub": user.email, "user_id": user.user_id})
    return {"access_token": access_token, "token_type": "bearer"}

@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(
    user_data: schemas.UserRegister,
    db: AsyncSession = Depends(get_db)
):
    # Проверка email
    if await db.scalar(select(1).where(models.User.email == user_data.email)):
        raise HTTPException(400, "Пользователь с таким email уже существует")
    
    # Проверка username
    if await db.scalar(select(1).where(models.User.username == user_data.username)):
        raise HTTPException(400, "Пользователь с таким именем уже существует")

    hashed_password = pwd_context.hash(user_data.password)

    query = insert(models.User).values(
        username=user_data.username,
        email=user_data.email,
        password_hash=hashed_password
    ).returning(models.User.user_id, models.User.username, models.User.email)

    result = await db.execute(query)
    await db.commit()
    
    user = result.mappings().one()

    access_token = create_access_token(
        data={"sub": user.email, "user_id": user.user_id}
    )

    return {
        "message": "Регистрация успешна",
        "access_token": access_token,
        "token_type": "bearer",
        "user": dict(user)
    }