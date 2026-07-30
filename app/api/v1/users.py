from typing import Annotated

from fastapi import APIRouter, Depends, Header, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.user import User, UserRole
from app.schemas.user import (GhibliResourceResponse, UserCreate, UserListResponse,
                              UserRead, UserUpdate)
from app.services.ghibli_client import GhibliClient


SUPPORTED_ROLES = {role.value for role in UserRole}

router = APIRouter(prefix="/users", tags=["users"])


def get_api_key(x_api_key: Annotated[str | None, Header(alias="X-API-Key")] = None) -> str:
    from app.core.config import get_settings

    settings = get_settings()
    if x_api_key != settings.api_key:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid API key")
    return x_api_key


@router.post("/", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def create_user(payload: UserCreate, db: Session = Depends(get_db), _: str = Depends(get_api_key)) -> User:
    existing = db.query(User).filter(User.email == payload.email).first()
    if payload.role.value not in SUPPORTED_ROLES:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Invalid role")
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")

    user = User(name=payload.name, email=str(payload.email), role=payload.role.value)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.get("/", response_model=UserListResponse)
def list_users(
    db: Session = Depends(get_db),
    _: str = Depends(get_api_key),
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
) -> UserListResponse:
    total = db.query(User).count()
    users = db.query(User).order_by(User.created_at.desc()).offset((page - 1) * size).limit(size).all()
    return UserListResponse(items=[UserRead.model_validate(user) for user in users], total=total, page=page, size=size)


@router.get("/{user_id}", response_model=UserRead)
def get_user(user_id: str, db: Session = Depends(get_db), _: str = Depends(get_api_key)) -> User:
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user


@router.patch("/{user_id}", response_model=UserRead)
def update_user(
    user_id: str,
    payload: UserUpdate,
    db: Session = Depends(get_db),
    _: str = Depends(get_api_key),
) -> User:
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    if payload.name is not None:
        user.name = payload.name
    if payload.email is not None:
        user.email = str(payload.email)
    if payload.role is not None:
        user.role = payload.role.value

    db.commit()
    db.refresh(user)
    return user


@router.delete("/{user_id}")
def delete_user(user_id: str, db: Session = Depends(get_db), _: str = Depends(get_api_key)) -> dict:
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    db.delete(user)
    db.commit()
    return {"deleted": True, "user_id": user_id}


@router.get("/{user_id}/ghibli", response_model=GhibliResourceResponse)
async def get_ghibli_resource(
    user_id: str,
    db: Session = Depends(get_db),
    _: str = Depends(get_api_key),
    resource: str | None = Query(default=None),
) -> GhibliResourceResponse:
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    role = UserRole(user.role)
    allowed_resource = resource or role.value if role is not UserRole.admin else resource or "films"
    if role is not UserRole.admin and allowed_resource != role.value:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Role cannot access this resource")

    client = GhibliClient()
    try:
        payload = await client.get_resource(allowed_resource)
    finally:
        await client.close()
    return GhibliResourceResponse(role=role.value, resource=allowed_resource, data=payload)
