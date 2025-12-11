from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_active_user
from app.schemas.user import UserUpdate, PasswordUpdate
from app.models.user import User
from app.database import get_db

router = APIRouter(prefix="/profile", tags=["profile"])

# ---------------------------
# GET Profile Page (HTML)
# ---------------------------
@router.get("", response_class=HTMLResponse)
def profile_page(request: Request):
    return request.app.state.templates.TemplateResponse(
        "profile.html",
        {"request": request}
    )

# ---------------------------
# POST Update Profile Info
# ---------------------------
@router.post("/update")
def update_profile(
    update_data: UserUpdate,
    current_user=Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == current_user.id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if update_data.first_name:
        user.first_name = update_data.first_name
    if update_data.last_name:
        user.last_name = update_data.last_name
    if update_data.email:
        user.email = update_data.email
    if update_data.username:
        user.username = update_data.username

    db.commit()
    db.refresh(user)

    return {"message": "Profile updated successfully"}

# ---------------------------
# POST Change Password
# ---------------------------
@router.post("/change-password")
def change_password(
    pwd_data: PasswordUpdate,
    current_user=Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == current_user.id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if not user.verify_password(pwd_data.current_password):
        raise HTTPException(status_code=400, detail="Incorrect current password")

    user.password = User.hash_password(pwd_data.new_password)
    db.commit()
    return {"message": "Password changed successfully"}