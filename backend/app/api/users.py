from fastapi import APIRouter, Depends, HTTPException
from typing import List
from uuid import UUID
from supabase import Client

from app.core.supabase import get_supabase
from app.models.user import User, UserCreate, UserUpdate
from app.services.user_service import UserService

router = APIRouter(prefix="/users", tags=["users"])

@router.post("/", response_model=User, status_code=201)
async def create_user(
    user: UserCreate,
    supabase: Client = Depends(get_supabase)
):
    """Create a new user"""
    service = UserService(supabase)
    
    # Check if email already exists
    existing = await service.get_user_by_email(user.email)
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    return await service.create_user(user)

@router.get("/{user_id}", response_model=User)
async def get_user(
    user_id: UUID,
    supabase: Client = Depends(get_supabase)
):
    """Get user by ID"""
    service = UserService(supabase)
    user = await service.get_user(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@router.get("/", response_model=List[User])
async def list_users(
    skip: int = 0,
    limit: int = 100,
    supabase: Client = Depends(get_supabase)
):
    """List all users with pagination"""
    service = UserService(supabase)
    return await service.list_users(skip=skip, limit=limit)

@router.patch("/{user_id}", response_model=User)
async def update_user(
    user_id: UUID,
    user_update: UserUpdate,
    supabase: Client = Depends(get_supabase)
):
    """Update user"""
    service = UserService(supabase)
    user = await service.update_user(user_id, user_update)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@router.delete("/{user_id}", status_code=204)
async def delete_user(
    user_id: UUID,
    supabase: Client = Depends(get_supabase)
):
    """Delete user"""
    service = UserService(supabase)
    success = await service.delete_user(user_id)
    if not success:
        raise HTTPException(status_code=404, detail="User not found")
