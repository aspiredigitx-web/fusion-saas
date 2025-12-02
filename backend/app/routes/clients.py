from fastapi import APIRouter

router = APIRouter(tags=["clients"])

@router.get("/clients/health")
async def clients_health():
    return {"status": "ok"}

