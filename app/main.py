from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from contextlib import asynccontextmanager

from app.database import get_db, init_db, close_db
from app.crud import UserCRUD, AdCRUD
from app.schemas import UserCreate, UserResponse, AdCreate, AdResponse, Token
from app.security import get_password_hash, verify_password, create_access_token, get_current_user

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await init_db()
    yield
    # Shutdown
    await close_db()

app = FastAPI(
    title="GHealth Backend",
    version="1.0.0",
    description="G-Healthmatics Ads Platform Backend API",
    lifespan=lifespan
)

@app.get("/health")
async def health():
    return {"status": "ok", "service": "ghealth-backend"}

@app.post("/api/v1/auth/register", response_model=UserResponse, status_code=201)
async def register(user_data: UserCreate, db: AsyncSession = Depends(get_db)):
    if await UserCRUD.get_by_username(db, user_data.username):
        raise HTTPException(400, "Username taken")
    hashed = get_password_hash(user_data.password)
    user = await UserCRUD.create(db, user_data, hashed)
    return user

@app.post("/api/v1/auth/login", response_model=Token)
async def login(form: OAuth2PasswordRequestForm = Depends(), db: AsyncSession = Depends(get_db)):
    user = await UserCRUD.get_by_username(db, form.username)
    if not user or not verify_password(form.password, user.hashed_password):
        raise HTTPException(401, "Invalid credentials")
    return {"access_token": create_access_token({"sub": user.username, "user_id": user.id})}

@app.post("/api/v1/ads", response_model=AdResponse, status_code=201)
async def create_ad(ad: AdCreate, current_user=Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    return await AdCRUD.create(db, ad, current_user.id)

@app.get("/api/v1/ads")
async def list_ads(skip: int = 0, limit: int = 20, db: AsyncSession = Depends(get_db)):
    items, total = await AdCRUD.list_ads(db, skip, limit)
    return {"total": total, "items": items}

@app.get("/api/v1/ads/{ad_id}")
async def get_ad(ad_id: int, db: AsyncSession = Depends(get_db)):
    ad = await AdCRUD.get_by_id(db, ad_id)
    if not ad:
        raise HTTPException(404, "Ad not found")
    return ad

@app.delete("/api/v1/ads/{ad_id}", status_code=204)
async def delete_ad(ad_id: int, current_user=Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    ad = await AdCRUD.get_by_id(db, ad_id)
    if not ad or ad.owner_id != current_user.id:
        raise HTTPException(403, "Not authorized")
    await AdCRUD.delete(db, ad_id)
