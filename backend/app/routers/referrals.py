from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app import schemas, models
from app.database import get_db
from app.dependencies import get_current_user
from app.models import User
import hashlib

router = APIRouter(prefix="/api/v1/referrals", tags=["Referrals"])

def generate_referral_code(user_id: int) -> str:
    return hashlib.md5(f"fortune-{user_id}".encode()).hexdigest()[:8]

@router.post("/generate", response_model=schemas.ReferralOut)
async def generate_referral(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    existing = await db.execute(
        select(models.Referral).where(models.Referral.referrer_id == current_user.id)
    )
    if existing.scalars().first():
        raise HTTPException(status_code=400, detail="Referral code already exists")
    code = generate_referral_code(current_user.id)
    referral = models.Referral(
        referrer_id=current_user.id,
        referral_code=code,
        status="pending"
    )
    db.add(referral)
    await db.commit()
    await db.refresh(referral)
    return referral

@router.get("/generate", response_model=schemas.ReferralOut)
async def generate_referral_get(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    existing = await db.execute(
        select(models.Referral).where(models.Referral.referrer_id == current_user.id)
    )
    ref = existing.scalars().first()
    if ref:
        return ref
    code = generate_referral_code(current_user.id)
    referral = models.Referral(
        referrer_id=current_user.id,
        referral_code=code,
        status="pending"
    )
    db.add(referral)
    await db.commit()
    await db.refresh(referral)
    return referral

@router.post("/apply", response_model=schemas.Message)
async def apply_referral(
    code: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(models.Referral).where(models.Referral.referral_code == code)
    )
    referral = result.scalars().first()
    if not referral:
        raise HTTPException(status_code=404, detail="Invalid referral code")
    if referral.referred_user_id:
        raise HTTPException(status_code=400, detail="Code already used")
    if referral.referrer_id == current_user.id:
        raise HTTPException(status_code=400, detail="Cannot refer yourself")
    referral.referred_user_id = current_user.id
    referral.status = "successful"
    await db.commit()
    return {"detail": "Referral applied successfully"}
