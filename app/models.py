from sqlalchemy import Column, ForeignKey,Integer, String, DateTime, Enum
from sqlalchemy.orm import relationship
from app.database import Base  
from datetime import datetime,timezone
from app.schemas import TaskStatus

class Task(Base):
    __tablename__ = 'tasks'

    id = Column(Integer, primary_key = True, index = True)
    title = Column(String, nullable = False,index = True)
    description = Column(String)
    status = Column(Enum(TaskStatus), default = TaskStatus.PENDING)
    created_at = Column(DateTime, default = datetime.now(timezone.utc))
    user_id = Column(Integer,ForeignKey('users.id'),nullable = False)
    due_date = Column(DateTime, nullable = True)

    owner = relationship('User', back_populates = 'tasks')

class User(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key = True, index = True)
    username = Column(String, unique = True, index = True, nullable = False)
    hashed_password = Column(String, nullable = False)

    tasks = relationship("Task", back_populates="owner",cascade = 'all,delete-orphan')