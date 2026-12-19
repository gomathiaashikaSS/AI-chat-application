from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(
        min_length=1,
        max_length=2000
    )


class SessionResponse(BaseModel):
    session_id: int
    message: str


class MessageResponse(BaseModel):
    id: int
    role: str
    content: str
    tokens: int
    cost: float