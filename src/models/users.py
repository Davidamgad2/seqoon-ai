from src.db.base_model import BaseModel
from sqlmodel import Field
from pydantic import EmailStr


class User(BaseModel, table=True):
    __tablename__ = "users"
    __table_args__ = {"extend_existing": True}

    username: str = Field(unique=True, index=True)
    email: EmailStr = Field(unique=True, index=True)
    password: str
    is_active: bool = Field(default=True)
    is_superuser: bool = Field(default=False)


class BlacklistedToken(BaseModel, table=True):
    __tablename__ = "blacklisted_tokens"
    __table_args__ = {"extend_existing": True}
    token: str = Field(sa_column_kwargs={"unique": True, "index": True})
