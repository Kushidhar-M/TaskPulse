from fastapi import APIRouter,Depends,HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import UserCreate,Token
from app.models import User
from app.core.security import hash_pwd,verify_pwd
from app.core.auth import create_access_token

router = APIRouter(prefix='/auth',tags=['Auth'])

@router.post('/register',response_model=Token)
def register(user_data :UserCreate, db: Session = Depends(get_db)):

    existing_user = db.query(User).filter(User.username == user_data.username).first()
    if existing_user: 
       raise HTTPException(status_code=400,detail='User already exists')
    
    new_user = User(username = user_data.username,
                    hashed_password = hash_pwd(user_data.password))
    
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    access_token = create_access_token({'sub': str(new_user.id)})

    return {'access_token': access_token, "token_type": 'bearer'}

@router.post('/login',response_model=Token)
def login(user_data: OAuth2PasswordRequestForm = Depends(), db : Session = Depends(get_db)):

    user = db.query(User).filter(User.username == user_data.username).first()

    if not user:
        raise HTTPException(status_code=401,detail='Invalid credentials')
    
    if not verify_pwd(user_data.password,user.hashed_password):
        raise HTTPException(status_code = 401,detail = 'invalid credentials')
    
    access_token = create_access_token({'sub': str(user.id)})

    return {'access_token': access_token, "token_type": 'bearer'}