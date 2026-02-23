from fastapi import APIRouter,Depends,HTTPException
from sqlalchemy import asc,select
from sqlalchemy.ext.asyncio import AsyncSession 

from app.schemas import TaskCreate,TaskResponse,TaskUpdateStatus,TaskUpdate,TaskStatus
from app.database import get_db
from app.models import Task,User
from app.core.dependencies import get_current_user

router = APIRouter(tags=['tasks'])

@router.get('/',response_model = list[TaskResponse],include_in_schema=False)
@router.get('/home',response_model = list[TaskResponse])
async def tasks(db: AsyncSession = Depends(get_db),current_user: User = Depends(get_current_user)):
    stmt = (select(Task)
            .where(
                Task.user_id == current_user.id,
                Task.status != TaskStatus.COMPLETED
            )
            .order_by(asc(Task.due_date))
        )
    
    result = await db.execute(stmt)
    tasks = result.scalars().all()

    return tasks

@router.post('/tasks',response_model = TaskResponse)
async def create_task(task: TaskCreate, db: AsyncSession= Depends(get_db),current_user: User = Depends(get_current_user)):
   new_task = Task(title = task.title, description = task.description, due_date = task.due_date,user_id = current_user.id)
   db.add(new_task)
   await db.commit()
   await db.refresh(new_task)
   return new_task

@router.patch('/tasks/{task_id}/status',response_model=TaskResponse)
async def update_task_status(task_id : int, task_update : TaskUpdateStatus, db: AsyncSession= Depends(get_db),current_user: User = Depends(get_current_user)):
    stmt = (select(Task)
        .where(
            Task.user_id == current_user.id,
            Task.id == task_id
        )
    )

    result = await db.execute(stmt)
    task = result.scalar_one_or_none()

    if not task:
        raise HTTPException(status_code = 404, detail = 'task not found')
    
    task.status = task_update.status

    if task_update.status == TaskStatus.COMPLETED:
        task.due_date = None
    
    await db.commit()
    await db.refresh(task)

    return task
    

@router.patch('/tasks/{task_id}',response_model=TaskResponse)
async def edit_task(task_id : int, task_update : TaskUpdate, db: AsyncSession= Depends(get_db),current_user: User = Depends(get_current_user)):
    
    stmt = (
        select(Task)
        .where(
            Task.user_id == current_user.id,
            Task.id == task_id
        )
    )

    result = await db.execute(stmt)
    task = result.scalar_one_or_none()

    if not task: 
        raise HTTPException(status_code=404, detail = 'task not found')
    
    for key,value in task_update.model_dump(exclude_unset= True).items():
        setattr(task,key,value)

    await db.commit()
    await db.refresh(task)

    return task


@router.delete('/tasks/{task_id}')
async def delete_task(task_id : int, db: AsyncSession= Depends(get_db),current_user: User = Depends(get_current_user)):

    stmt = (
        select(Task)
        .where(
            Task.user_id == current_user.id,
            Task.id == task_id
        )
    )

    result = await db.execute(stmt)
    task = result.scalar_one_or_none()

    if not task:
        raise HTTPException(status_code=404,detail= 'task not found')
    
    await db.delete(task)
    await db.commit()

    return {'message': 'Task successfully deleted'}


@router.get('/tasks/archive',response_model=list[TaskResponse])
async def archived_tasks(db:AsyncSession= Depends(get_db),current_user: User = Depends(get_current_user)):

    stmt = (
        select(Task)
        .where(
            Task.user_id == current_user.id,
            Task.status == TaskStatus.COMPLETED
        )
    )

    result = await db.execute(stmt)
    tasks = result.scalars().all()

    return tasks
    # tasks = db.query(Task)\
    # .filter(Task.user_id== current_user.id)\
    # .filter(Task.status == TaskStatus.COMPLETED).all()
    # return tasks