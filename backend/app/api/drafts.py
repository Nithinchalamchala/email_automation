from fastapi import APIRouter

router = APIRouter(prefix="/drafts", tags=["Drafts"])

@router.get("/")
def get_drafts():
    return {"drafts": []}
