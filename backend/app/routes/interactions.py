from fastapi import APIRouter

router = APIRouter(tags=["interactions"])

@router.get("/interactions/health")
async def interactions_health():
    return {"status": "ok"}

