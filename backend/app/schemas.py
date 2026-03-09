from pydantic import BaseModel,ConfigDict
from enum import Enum
from datetime import datetime

class TaskStatus(str,Enum):
    PENDING = 'pending'
    COMPLETED = 'completed'

class TaskCreate(BaseModel):
    title : str 
    description : str | None = None
    due_date : datetime | None = None 

class TaskResponse(BaseModel):
    id : int 
    title : str 
    description : str | None = None 
    due_date : datetime | None = None
    status : TaskStatus

    model_config = ConfigDict(from_attributes = True) 

class TaskUpdateStatus(BaseModel):
    status : TaskStatus

class TaskUpdate(BaseModel):
    title : str | None = None
    description : str | None = None 
    due_date : datetime | None = None


##User Schemas 
class UserCreate(BaseModel):
    username : str 
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class RephraseRequest(BaseModel):
    description: str
