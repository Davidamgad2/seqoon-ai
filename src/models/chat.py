from src.db.base_model import BaseModel
from sqlmodel import Field
from typing import Optional
from uuid import UUID


class Question(BaseModel, table=True):
    __tablename__ = "messages"
    __table_args__ = {"extend_existing": True}

    question: str
    answer: Optional[str] = Field(default=None)
    sender_id: UUID = Field(foreign_key="users.id")
