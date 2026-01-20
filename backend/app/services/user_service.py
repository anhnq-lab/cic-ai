from typing import List, Optional
from uuid import UUID
from supabase import Client
from app.models.user import User, UserCreate, UserUpdate

class UserService:
    def __init__(self, supabase: Client):
        self.supabase = supabase
        self.table = "users"

    async def create_user(self, user: UserCreate) -> User:
        """Create a new user"""
        response = self.supabase.table(self.table).insert(user.model_dump()).execute()
        return User(**response.data[0])

    async def get_user(self, user_id: UUID) -> Optional[User]:
        """Get user by ID"""
        response = self.supabase.table(self.table).select("*").eq("id", str(user_id)).execute()
        if response.data:
            return User(**response.data[0])
        return None

    async def get_user_by_email(self, email: str) -> Optional[User]:
        """Get user by email"""
        response = self.supabase.table(self.table).select("*").eq("email", email).execute()
        if response.data:
            return User(**response.data[0])
        return None

    async def list_users(self, skip: int = 0, limit: int = 100) -> List[User]:
        """List all users with pagination"""
        response = (
            self.supabase.table(self.table)
            .select("*")
            .range(skip, skip + limit - 1)
            .execute()
        )
        return [User(**user) for user in response.data]

    async def update_user(self, user_id: UUID, user_update: UserUpdate) -> Optional[User]:
        """Update user"""
        update_data = user_update.model_dump(exclude_unset=True)
        if not update_data:
            return await self.get_user(user_id)
        
        response = (
            self.supabase.table(self.table)
            .update(update_data)
            .eq("id", str(user_id))
            .execute()
        )
        if response.data:
            return User(**response.data[0])
        return None

    async def delete_user(self, user_id: UUID) -> bool:
        """Delete user"""
        response = self.supabase.table(self.table).delete().eq("id", str(user_id)).execute()
        return len(response.data) > 0
