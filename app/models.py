from sqlalchemy import Column,Integer, String, DateTime, Enum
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