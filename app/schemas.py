from pydantic import BaseModel,ConfigDict
from enum import Enum
from datetime import datetime

class TaskStatus(str,Enum):
    PENDING = 'pending'
    IN_PROGRESS = 'in_progress'
    COMPLETED = 'completed'

# class Urgency(str,Enum):
#     OVERDUE = 'Overdue'
#     CRITICAL = 'Critical'
#     SOON = 'Soon'
#     UPCOMING = 'Upcoming'

class TaskCreate(BaseModel):
    title : str 
    description : str | None = None
    due_date : str| None = None 

class TaskResponse(BaseModel):
    id : int 
    title : str 
    description : str | None = None 
    due_date : datetime | None = None
    status : TaskStatus
    created_at : datetime 

    model_config = ConfigDict(from_attributes = True) 

class TaskUpdateStatus(BaseModel):
    status : TaskStatus

class TaskUpdate(BaseModel):
    title : str | None = None
    description : str | None = None 
    due_date : str | None = None


##User Schemas 
class UserCreate(BaseModel):
    username : str 
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str
