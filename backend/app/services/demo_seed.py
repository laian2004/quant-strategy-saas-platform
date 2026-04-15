from __future__ import annotations

from sqlalchemy import select

from app.core.config import settings
from app.core.database import async_session
from app.core.security import hash_password
from app.models.strategy import Strategy
from app.models.user import User
from app.templates.ma_cross import TEMPLATE as MA_TEMPLATE
from app.templates.momentum import TEMPLATE as MOMENTUM_TEMPLATE


async def seed_demo_data() -> None:
    if not settings.SEED_DEMO_DATA:
        return

    async with async_session() as session:
        existing = await session.execute(select(User).where(User.username == settings.DEMO_USERNAME))
        user = existing.scalar_one_or_none()
        if user is None:
            user = User(
                username=settings.DEMO_USERNAME,
                email=settings.DEMO_EMAIL,
                hashed_password=hash_password(settings.DEMO_PASSWORD),
            )
            session.add(user)
            await session.flush()
            await session.refresh(user)
        else:
            # Keep the demo account aligned with the current hashing scheme so
            # local demos remain usable even after auth implementation changes.
            user.email = settings.DEMO_EMAIL
            user.hashed_password = hash_password(settings.DEMO_PASSWORD)

        strategies = await session.execute(select(Strategy).where(Strategy.user_id == user.id))
        existing_names = {strategy.name for strategy in strategies.scalars().all()}
        for template in (MA_TEMPLATE, MOMENTUM_TEMPLATE):
            if template["name"] in existing_names:
                continue
            session.add(
                Strategy(
                    name=template["name"],
                    description=template["description"],
                    code=template["code"],
                    user_id=user.id,
                )
            )
        await session.commit()
