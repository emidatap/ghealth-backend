from sqlalchemy import select, update, delete, func, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional, List, Tuple
from app.models import User, Ad, AdStatus
from app.schemas import UserCreate, AdCreate

class UserCRUD:
    @staticmethod
    async def get_by_username(db: AsyncSession, username: str) -> Optional[User]:
        result = await db.execute(select(User).where(User.username == username))
        return result.scalar_one_or_none()

    @staticmethod
    async def get_by_id(db: AsyncSession, user_id: int) -> Optional[User]:
        result = await db.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()

    @staticmethod
    async def create(db: AsyncSession, user_data: UserCreate, hashed_pw: str) -> User:
        user = User(**user_data.model_dump(exclude={"password"}), hashed_password=hashed_pw)
        db.add(user)
        await db.commit()
        await db.refresh(user)
        return user

class AdCRUD:
    @staticmethod
    async def create(db: AsyncSession, ad_data: AdCreate, owner_id: int) -> Ad:
        ad = Ad(**ad_data.model_dump(), owner_id=owner_id)
        db.add(ad)
        await db.commit()
        await db.refresh(ad)
        return ad

    @staticmethod
    async def list_ads(db: AsyncSession, skip: int = 0, limit: int = 20) -> Tuple[List[Ad], int]:
        query = select(Ad).offset(skip).limit(limit).order_by(Ad.created_at.desc())
        result = await db.execute(query)
        total = await db.execute(select(func.count()).select_from(Ad))
        return result.scalars().all(), total.scalar()

    @staticmethod
    async def get_by_id(db: AsyncSession, ad_id: int) -> Optional[Ad]:
        result = await db.execute(select(Ad).where(Ad.id == ad_id))
        return result.scalar_one_or_none()

    @staticmethod
    async def delete(db: AsyncSession, ad_id: int) -> bool:
        result = await db.execute(delete(Ad).where(Ad.id == ad_id))
        await db.commit()
        return result.rowcount > 0
