from fastapi import APIRouter, Depends, HTTPException
from app.dependencies import get_current_user
from app.schemas import User

router = APIRouter(prefix="/users", tags=["users"])

@router.get("/me", response_model=User)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user

@router.get("/{user_id}", response_model=User)
def get_user(
    user_id: int,
    current_user: User = Depends(get_current_user)
):
    if user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Not allowed")
    return User(id=user_id, role="user")