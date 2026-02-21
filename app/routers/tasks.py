from fastapi import APIRouter,Depends,HTTPException
from sqlalchemy import asc
from sqlalchemy.orm import Session

from app.schemas import TaskCreate,TaskResponse,TaskUpdateStatus,TaskUpdate,TaskStatus
from app.database import get_db
from app.models import Task,User
from app.core.dependencies import get_current_user

router = APIRouter(tags=['tasks'])

@router.get('/',response_model = list[TaskResponse],include_in_schema=False)
@router.get('/home',response_model = list[TaskResponse])
async def tasks(db: Session = Depends(get_db),current_user: User = Depends(get_current_user)):
    tasks = db.query(Task)\
    .filter(Task.user_id == current_user.id)\
    .filter(Task.status != TaskStatus.COMPLETED)\
    .order_by(asc(Task.due_date))\
    .all()
    return tasks

@router.post('/tasks',response_model = TaskResponse)
async def create_task(task: TaskCreate, db: Session = Depends(get_db),current_user: User = Depends(get_current_user)):
   new_task = Task(title = task.title, description = task.description, due_date = task.due_date,user_id = current_user.id)
   db.add(new_task)
   db.commit()
   db.refresh(new_task)
   return new_task

@router.patch('/tasks/{task_id}/status',response_model=TaskResponse)
async def update_task_status(task_id : int, task_update : TaskUpdateStatus, db: Session = Depends(get_db),current_user: User = Depends(get_current_user)):
    task = db.query(Task)\
    .filter(Task.user_id == current_user.id)\
    .filter(Task.id == task_id).first() 

    if not task:
        raise HTTPException(status_code = 404, detail = 'task not found')
    
    task.status = task_update.status

    #if the task is marked completed, set due_date to None
    if task_update.status == TaskStatus.COMPLETED:
        task.due_date = None

    db.commit()
    db.refresh(task)
    return task

@router.patch('/tasks/{task_id}',response_model=TaskResponse)
async def edit_task(task_id : int, task_update : TaskUpdate, db: Session = Depends(get_db),current_user: User = Depends(get_current_user)):
    task = db.query(Task)\
        .filter(Task.user_id == current_user.id)\
        .filter(Task.id == task_id).first()

    if not task:
        raise HTTPException(status_code = 404, detail = 'task not found')
    
    for key,value in task_update.model_dump(exclude_unset = True).items():
        setattr(task,key,value)
    
    db.commit() 
    db.refresh(task)
    return task

@router.delete('/tasks/{task_id}')
async def delete_task(task_id : int, db: Session = Depends(get_db),current_user: User = Depends(get_current_user)):
    task = db.query(Task)\
    .filter(Task.user_id == current_user.id)\
    .filter(Task.id == task_id).first()

    if not task:
        raise HTTPException(status_code=404,detail='task not found')
    db.delete(task)
    db.commit()
    
    return {'message' : 'Task successfully deleted'}

@router.get('/tasks/archive',response_model=list[TaskResponse])
async def archived_tasks(db:Session = Depends(get_db),current_user: User = Depends(get_current_user)):
    tasks = db.query(Task)\
    .filter(Task.user_id== current_user.id)\
    .filter(Task.status == TaskStatus.COMPLETED).all()
    return tasks