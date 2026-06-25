"""
Chat API: POST /api/chat
Handles both authenticated users (persistent history) and anonymous sessions.
"""

import time
import uuid
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc

from db.database import get_db
from db.models import User, ChatSession, ChatLog
from api.auth import get_current_user
from core.data_fetcher import fetch_all_environmental_data, get_coords
from core.risk_engine import compute_risk_score
from core import rag_pipeline

router = APIRouter()


# ─── Schemas ─────────────────────────────────────────────────────────────────

class ChatRequest(BaseModel):
    message: str
    city: str = "Delhi"
    session_id: str | None = None   # Provided by client for continuity


class MessageItem(BaseModel):
    role: str           # "user" | "assistant"
    content: str
    created_at: str | None = None


class ChatResponse(BaseModel):
    answer: str
    session_id: str
    language: str
    model: str
    citations: list[dict]
    risk: dict
    weather: dict
    aqi: dict
    flood: dict
    is_authenticated: bool


class HistoryResponse(BaseModel):
    sessions: list[dict]


# ─── Routes ──────────────────────────────────────────────────────────────────

@router.post("/chat", response_model=ChatResponse)
async def chat(
    req: ChatRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User | None = Depends(get_current_user),
):
    """
    Main chat endpoint.
    - Authenticated users: chat is saved to their account (persistent history)
    - Anonymous users: session_id is used for in-browser continuity only (not saved permanently)
    """
    start_time = time.time()

    # ── 1. Determine session ──────────────────────────────────────────────────
    if req.session_id:
        session_id = req.session_id
    else:
        session_id = str(uuid.uuid4())

    # ── 2. Fetch all environmental data concurrently ───────────────────────
    env_raw = await fetch_all_environmental_data(req.city)
    weather = env_raw["weather"]
    aqi_data = env_raw["aqi"]
    flood_data = env_raw["flood"]
    lat, lon = get_coords(req.city)

    # ── 3. Compute risk scores ─────────────────────────────────────────────
    risk_report = compute_risk_score(weather, aqi_data, flood_data)
    risk_dict = risk_report.to_dict()

    # ── 4. RAG + LLM ──────────────────────────────────────────────────────
    env_context = {
        "city": req.city,
        "weather": weather,
        "aqi": aqi_data,
        "flood": flood_data,
        "risk": risk_dict,
    }
    rag_result = await rag_pipeline.answer_query(req.message, env_context)

    response_time_ms = int((time.time() - start_time) * 1000)

    # ── 5. Persist to DB (authenticated users always; anonymous users per-session) ─
    if current_user:
        # Ensure session exists for this user
        existing_session = await db.execute(
            select(ChatSession).where(ChatSession.session_id == session_id)
        )
        session_obj = existing_session.scalar_one_or_none()
        if not session_obj:
            session_obj = ChatSession(
                session_id=session_id,
                user_id=current_user.id,
                city=req.city,
                language=rag_result["language"],
            )
            db.add(session_obj)
            await db.flush()

        log = ChatLog(
            session_id=session_id,
            user_message=req.message,
            ai_response=rag_result["answer"],
            detected_language=rag_result["language"],
            city=req.city,
            latitude=lat,
            longitude=lon,
            risk_level=risk_report.overall.value,
            llm_model=rag_result["model"],
            response_time_ms=response_time_ms,
        )
        db.add(log)
        await db.commit()

    return ChatResponse(
        answer=rag_result["answer"],
        session_id=session_id,
        language=rag_result["language"],
        model=rag_result["model"],
        citations=rag_result["citations"],
        risk=risk_dict,
        weather=weather,
        aqi=aqi_data,
        flood=flood_data,
        is_authenticated=current_user is not None,
    )


@router.get("/chat/history", response_model=HistoryResponse)
async def get_chat_history(
    db: AsyncSession = Depends(get_db),
    current_user: User | None = Depends(get_current_user),
):
    """
    Get all chat sessions for the authenticated user.
    Anonymous users receive an empty list.
    """
    if not current_user:
        return HistoryResponse(sessions=[])

    result = await db.execute(
        select(ChatSession)
        .where(ChatSession.user_id == current_user.id)
        .order_by(desc(ChatSession.updated_at))
        .limit(50)
    )
    sessions = result.scalars().all()

    session_list = []
    for s in sessions:
        # Get last message as preview
        last_msg_res = await db.execute(
            select(ChatLog)
            .where(ChatLog.session_id == s.session_id)
            .order_by(desc(ChatLog.created_at))
            .limit(1)
        )
        last_msg = last_msg_res.scalar_one_or_none()

        session_list.append({
            "session_id": s.session_id,
            "city": s.city,
            "language": s.language,
            "created_at": s.created_at.isoformat(),
            "last_message": last_msg.user_message[:80] if last_msg else "",
            "last_response": last_msg.ai_response[:120] if last_msg else "",
        })

    return HistoryResponse(sessions=session_list)


@router.get("/chat/session/{session_id}")
async def get_session_messages(
    session_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User | None = Depends(get_current_user),
):
    """Get all messages for a specific chat session (authenticated only)."""
    if not current_user:
        raise HTTPException(401, "Login required to retrieve saved sessions.")

    # Verify session belongs to user
    session_res = await db.execute(
        select(ChatSession).where(
            ChatSession.session_id == session_id,
            ChatSession.user_id == current_user.id,
        )
    )
    session_obj = session_res.scalar_one_or_none()
    if not session_obj:
        raise HTTPException(404, "Session not found.")

    msgs_res = await db.execute(
        select(ChatLog)
        .where(ChatLog.session_id == session_id)
        .order_by(ChatLog.created_at)
    )
    messages = msgs_res.scalars().all()

    flat_messages = []
    for m in messages:
        flat_messages.append({
            "role": "user",
            "content": m.user_message,
            "created_at": m.created_at.isoformat(),
        })
        flat_messages.append({
            "role": "assistant",
            "content": m.ai_response,
            "model": m.llm_model,
            "created_at": m.created_at.isoformat(),
        })

    return {
        "session_id": session_id,
        "city": session_obj.city,
        "messages": flat_messages,
    }
