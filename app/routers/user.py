from fastapi import APIRouter, HTTPException

from app.models.user import User
from app.services.user import get_all_user, get_user_profile_by_id

router = APIRouter(
    prefix="/users",
    tags=["users"],
)

@router.get("/", response_model=list[User])
def get_all_users():
    users = get_all_user()
    if not users:
        raise HTTPException(status_code=404, detail="No users found")
    return users

@router.get("/profile/{user_id}")
def get_user_profile(user_id: str):
    profile = get_user_profile_by_id(user_id)
    if not profile:
        raise HTTPException(status_code=404, detail="User not found")
    return profile
