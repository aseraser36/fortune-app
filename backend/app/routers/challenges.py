from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.sql import func
from typing import Optional
from app import schemas, models
from app.database import get_db
from app.dependencies import get_current_user
from app.models import User

router = APIRouter(prefix="/api/v1/challenges", tags=["Challenges"])

@router.get("/daily", response_model=schemas.ChallengeOut)
async def get_daily_challenge(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(models.Challenge).where(models.Challenge.is_daily == True).limit(1)
    )
    challenge = result.scalars().first()
    if not challenge:
        raise HTTPException(status_code=404, detail="No challenge found")
    progress_result = await db.execute(
        select(models.UserChallengeProgress).where(
            models.UserChallengeProgress.user_id == current_user.id,
            models.UserChallengeProgress.challenge_id == challenge.id,
            models.UserChallengeProgress.status == "completed"
        )
    )
    completed = progress_result.scalars().first() is not None
    return {
        "id": challenge.id,
        "title": challenge.title,
        "description": challenge.description,
        "category": challenge.category,
        "difficulty": challenge.difficulty,
        "is_daily": challenge.is_daily,
        "completed": completed
    }

@router.get("")
async def get_challenges(
    category: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    query = select(models.Challenge).where(models.Challenge.is_daily == False)
    if category:
        query = query.where(func.lower(models.Challenge.category) == category.lower())
    query = query.order_by(models.Challenge.id)
    result = await db.execute(query)
    challenges = result.scalars().all()
    response = []
    for c in challenges:
        pr = await db.execute(
            select(models.UserChallengeProgress).where(
                models.UserChallengeProgress.user_id == current_user.id,
                models.UserChallengeProgress.challenge_id == c.id,
                models.UserChallengeProgress.status == "completed"
            )
        )
        completed = pr.scalars().first() is not None
        response.append({
            "id": c.id,
            "title": c.title,
            "description": c.description,
            "category": c.category,
            "completed": completed,
        })
    return response

@router.post("/{challenge_id}/complete", response_model=schemas.ChallengeProgressOut)
async def complete_challenge(
    challenge_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    cr = await db.execute(select(models.Challenge).where(models.Challenge.id == challenge_id))
    challenge = cr.scalars().first()
    if not challenge:
        raise HTTPException(status_code=404, detail="Challenge not found")
    er = await db.execute(
        select(models.UserChallengeProgress).where(
            models.UserChallengeProgress.user_id == current_user.id,
            models.UserChallengeProgress.challenge_id == challenge_id,
            models.UserChallengeProgress.status == "completed"
        )
    )
    if er.scalars().first():
        raise HTTPException(status_code=400, detail="Challenge already completed")
    progress = models.UserChallengeProgress(
        user_id=current_user.id,
        challenge_id=challenge_id,
        status="completed",
        completed_at=func.now()
    )
    db.add(progress)
    await db.commit()
    await db.refresh(progress)
    return progress

@router.get("/{challenge_id}/progress", response_model=schemas.ChallengeProgressOut)
async def get_challenge_progress(
    challenge_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(models.UserChallengeProgress).where(
            models.UserChallengeProgress.user_id == current_user.id,
            models.UserChallengeProgress.challenge_id == challenge_id,
            models.UserChallengeProgress.status == "completed"
        )
    )
    progress = result.scalars().first()
    if not progress:
        raise HTTPException(status_code=404, detail="Progress not found")
    return progress