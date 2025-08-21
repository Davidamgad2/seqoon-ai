from pydantic import BaseModel, Field
from typing import List, Optional
from uuid import UUID
from datetime import datetime


class ChatAskRequest(BaseModel):
    question: str = Field(
        ..., min_length=1, max_length=2000, description="The question to ask the LLM"
    )


class ChatMessageResponse(BaseModel):
    id: UUID
    question: str
    answer: Optional[str]
    sender_id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ChatAskImmediateResponse(BaseModel):
    message: ChatMessageResponse
    status: str = "processing"
    detail: str = "Answer is being generated in the background"


class ChatHistoryResponse(BaseModel):
    messages: List[ChatMessageResponse]
    total: int
    page: int
    per_page: int


class ChatAllResponse(BaseModel):
    messages: List[ChatMessageResponse]
    total: int
    page: int
    per_page: int
