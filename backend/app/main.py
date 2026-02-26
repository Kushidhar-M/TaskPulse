from fastapi import FastAPI
from contextlib import asynccontextmanager

from app.database import engine,Base
from app.routers import tasks,user,ai_helper

@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn: 
        await conn.run_sync(Base.metadata.create_all)
    yield
    await engine.dispose()

app =FastAPI(title='TaskPulse',lifespan=lifespan)


app.include_router(tasks.router)
app.include_router(user.router)
app.include_router(ai_helper.router)