from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import models, schemas
from database import get_db
from auth import hash_password, verify_password, create_access_token, get_current_user
from datetime import timedelta

router = APIRouter(prefix="/users", tags=["users"])


# ===============================
# Get All Users
# ===============================
@router.get("/", response_model=list[schemas.User])
def get_users(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    return db.query(models.User).all()


# ===============================
# Get Current User
# ===============================
@router.get("/me", response_model=schemas.User)
def read_current_user(current_user: models.User = Depends(get_current_user)):
    return current_user


# ===============================
# Get User By ID
# ===============================
@router.get("/{user_id}", response_model=schemas.User)
def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


# ===============================
# Register User
# ===============================
@router.post("/register", response_model=schemas.User)
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):

    # تحقق من الإيميل
    if db.query(models.User).filter(models.User.email == user.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")

    # إنشاء المستخدم (بدون group_id)
    new_user = models.User(
        name=user.name,
        email=user.email,
        password=hash_password(user.password),
        role="user"
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


# ===============================
# Login
# ===============================
@router.post("/login")
def login(user: schemas.UserLogin, db: Session = Depends(get_db)):

    db_user = db.query(models.User).filter(models.User.email == user.email).first()

    if not db_user or not verify_password(user.password, db_user.password):
        raise HTTPException(status_code=400, detail="Invalid credentials")

    token = create_access_token(
        {
            "user_id": db_user.id,
            "email": db_user.email,
            "role": db_user.role
        },
        expires_delta=timedelta(minutes=60)
    )

    return {"access_token": token, "token_type": "bearer"}


# ===============================
# Update User
# ===============================
@router.put("/{user_id}", response_model=schemas.User)
def update_user(
    user_id: int,
    updated_user: schemas.UserUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):

    user = db.query(models.User).filter(models.User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # تحقق من الإيميل
    if updated_user.email:
        if db.query(models.User).filter(
            models.User.email == updated_user.email,
            models.User.id != user_id
        ).first():
            raise HTTPException(status_code=400, detail="Email already used")

    # تحديث البيانات
    if updated_user.name:
        user.name = updated_user.name
    if updated_user.email:
        user.email = updated_user.email
    if updated_user.password:
        user.password = hash_password(updated_user.password)

    db.commit()
    db.refresh(user)
    return user


# ===============================
# Delete User
# ===============================
@router.delete("/{user_id}")
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):

    user = db.query(models.User).filter(models.User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    db.delete(user)
    db.commit()

    return {"detail": "User deleted"}