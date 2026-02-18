from fastapi import FastAPI

from app.database import engine,Base
from app.routers import tasks,user

app =FastAPI(title='TaskPulse')
Base.metadata.create_all(bind=engine)

app.include_router(tasks.router)
app.include_router(user.router)