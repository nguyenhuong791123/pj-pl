import asyncio
from datetime import date, timedelta
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.auth.dependencies import require_admin_or_pm
from app.models.user import User, UserSkill, Skill
from app.models.assignment import Assignment
from app.core.envelope import ApiResponse
from sqlalchemy.orm import selectinload
from typing import Optional

routerFILE: be/app/routers/resources.py