from fastapi import APIRouter
from app.services.ai_service import rephrase

router = APIRouter(tags=['AI'])

@router.post('/tasks/rephrase')
async def rephrase_task(description):
    rephrased = rephrase(description)
    return rephrased