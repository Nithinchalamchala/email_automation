from fastapi import APIRouter

router = APIRouter(prefix="/settings", tags=["Settings"])

@router.get("/profile")
def get_style_profile():
    return {"style_profile": {}}
