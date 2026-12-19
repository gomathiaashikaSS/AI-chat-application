import math

from datetime import datetime, timedelta, timezone

from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from fastapi.responses import StreamingResponse

from sqlalchemy.orm import Session

from app.database import get_db
from app.models import ChatSession, Message
from app.schemas import ChatRequest
from app.dependencies import get_api_key

from app.services.chat_service import (
    generate_answer,
    count_tokens,
    calculate_cost,
    stream_text
)


router = APIRouter()


RATE_LIMIT = 20


@router.post("/sessions")
def create_session(
    db: Session = Depends(get_db),
    api_key_hash: str = Depends(get_api_key)
):
    new_session = ChatSession(
        api_key_hash=api_key_hash
    )

    db.add(new_session)
    db.commit()
    db.refresh(new_session)

    return {
        "session_id": new_session.id,
        "message": "Session created successfully"
    }


@router.post("/sessions/{session_id}/chat")
def chat(
    session_id: int,
    request: ChatRequest,
    db: Session = Depends(get_db),
    api_key_hash: str = Depends(get_api_key)
):

    # 1. Verify session ownership

    chat_session = db.query(ChatSession).filter(
        ChatSession.id == session_id,
        ChatSession.api_key_hash == api_key_hash
    ).first()

    if not chat_session:
        raise HTTPException(
            status_code=404,
            detail="Session not found"
        )

    # 2. Check rate limit across all sessions for this API key

    now = datetime.now(timezone.utc).replace(tzinfo=None)

    one_hour_ago = now - timedelta(hours=1)

    recent_messages = db.query(Message).filter(
        Message.api_key_hash == api_key_hash,
        Message.role == "user",
        Message.created_at >= one_hour_ago
    ).order_by(Message.created_at.asc()).all()

    if len(recent_messages) >= RATE_LIMIT:

        oldest_message = recent_messages[0]

        retry_after = max(
            1,
            math.ceil(
                (
                    oldest_message.created_at
                    + timedelta(hours=1)
                    - now
                ).total_seconds()
            )
        )

        raise HTTPException(
            status_code=429,
            detail="Rate limit exceeded",
            headers={"Retry-After": str(retry_after)}
        )

    # 3. Save user message

    user_tokens = count_tokens(request.message)

    user_message = Message(
        session_id=session_id,
        api_key_hash=api_key_hash,
        role="user",
        content=request.message,
        tokens=user_tokens,
        cost=0.0
    )

    db.add(user_message)
    db.commit()

    # 4. Load conversation history for this session

    history_records = db.query(Message).filter(
        Message.session_id == session_id
    ).order_by(Message.id.asc()).all()

    history = [
        {
            "role": item.role,
            "content": item.content
        }
        for item in history_records
    ]

    # 5. Generate assistant response with retries

    try:
        answer = generate_answer(
            request.message,
            history
        )

    except Exception:
        answer = (
            "Sorry, the AI service is temporarily unavailable. "
            "Please try again later."
        )

    # 6. Stream and save the final answer

    def response_generator():

        try:
            yield from stream_text(answer)

        finally:
            assistant_tokens = count_tokens(answer)

            total_tokens = user_tokens + assistant_tokens

            cost = calculate_cost(
                user_tokens,
                assistant_tokens
            )

            assistant_message = Message(
                session_id=session_id,
                api_key_hash=api_key_hash,
                role="assistant",
                content=answer,
                tokens=assistant_tokens,
                cost=cost
            )

            db.add(assistant_message)

            chat_session.total_tokens += total_tokens

            chat_session.total_cost += cost

            db.commit()

    return StreamingResponse(
        response_generator(),
        media_type="text/plain"
    )


@router.get("/sessions/{session_id}/messages")
def get_messages(
    session_id: int,
    db: Session = Depends(get_db),
    api_key_hash: str = Depends(get_api_key)
):

    chat_session = db.query(ChatSession).filter(
        ChatSession.id == session_id,
        ChatSession.api_key_hash == api_key_hash
    ).first()

    if not chat_session:
        raise HTTPException(
            status_code=404,
            detail="Session not found"
        )

    messages = db.query(Message).filter(
        Message.session_id == session_id
    ).order_by(Message.id.asc()).all()

    return {
        "session_id": session_id,
        "total_tokens": chat_session.total_tokens,
        "total_cost": chat_session.total_cost,
        "messages": [
            {
                "role": msg.role,
                "content": msg.content,
                "tokens": msg.tokens,
                "cost": msg.cost
            }
            for msg in messages
        ]
    }