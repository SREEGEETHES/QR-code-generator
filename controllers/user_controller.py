from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from business import user_handler

router = APIRouter(prefix="/api/users", tags=["users"])

class UserCreate(BaseModel):
    name: str
    city: str

class UserUpdate(BaseModel):
    name: Optional[str] = None
    city: Optional[str] = None

@router.get("/")
async def get_all_users():
    """
    Get all users
    """
    try:
        users = await user_handler.get_all_users()
        return {
            "success": True,
            "users": users
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{user_id}")
async def get_user(user_id: int):
    """
    Get a specific user by ID
    """
    try:
        user = await user_handler.get_user_by_id(user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        return {
            "success": True,
            "user": user
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/")
async def create_user(user_data: UserCreate):
    """
    Create a new user
    """
    try:
        user_id = await user_handler.create_user(user_data.name, user_data.city)
        return {
            "success": True,
            "message": "User created successfully",
            "user_id": user_id
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/{user_id}")
async def update_user(user_id: int, user_data: UserUpdate):
    """
    Update an existing user
    """
    try:
        success = await user_handler.update_user(user_id, user_data.dict(exclude_unset=True))
        if not success:
            raise HTTPException(status_code=404, detail="User not found")
        return {
            "success": True,
            "message": "User updated successfully"
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/{user_id}")
async def delete_user(user_id: int):
    """
    Delete a user
    """
    try:
        success = await user_handler.delete_user(user_id)
        if not success:
            raise HTTPException(status_code=404, detail="User not found")
        return {
            "success": True,
            "message": "User deleted successfully"
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))