from fastapi import APIRouter,Depends,HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.schemas import UserCreate,Token
from app.models import User
from app.core.security import hash_pwd,verify_pwd
from app.core.auth import create_access_token

router = APIRouter(prefix='/auth',tags=['Auth'])

@router.post('/register',response_model=Token)
async def register(user_data :UserCreate, db: AsyncSession= Depends(get_db)):

    stmt = (
       select(User)
       .where(
           User.username == user_data.username
       )
    )

    result = await db.execute(stmt)

    existing_user = result.scalar_one_or_none()

    if existing_user:
        raise HTTPException(status_code=400,detail = 'User already exists')
    
    new_user = User(
        username = user_data.username,
        hashed_password = hash_pwd(user_data.password)
        )
    
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)

    access_token = create_access_token({'sub': str(new_user.id)})

    return {'access_token': access_token, "token_type": 'bearer'}


@router.post('/login',response_model=Token)
async def login(user_data: OAuth2PasswordRequestForm = Depends(), db : AsyncSession= Depends(get_db)):

    stmt = (
        select(User)
        .where(
            User.username == user_data.username
        )
    )

    result = await db.execute(stmt)

    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(status_code=401,detail='Invalid credentials')
    
    if not verify_pwd(user_data.password,user.hashed_password):
        raise HTTPException(status_code = 401,detail = 'invalid credentials')
    
    access_token = create_access_token({'sub': str(user.id)})

    return {'access_token': access_token, "token_type": 'bearer'}