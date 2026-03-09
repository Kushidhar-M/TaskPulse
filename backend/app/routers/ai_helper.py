from fastapi import APIRouter
from app.services.ai_service import rephrase
from app.schemas import RephraseRequest

router = APIRouter(tags=['AI'])

@router.post('/tasks/rephrase')
def rephrase_task(request: RephraseRequest):
    rephrased = rephrase(request.description)
    return {'rephrased_text': rephrased}