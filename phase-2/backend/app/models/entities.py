"""
Database tables (User, Task) and API request/response schemas.
"""

from datetime import date, datetime, timezone
import re
from pydantic import BaseModel, Field, field_validator
from sqlmodel import Field as SQLField, SQLModel

EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
VALID_PRIORITIES = ("low", "medium", "high")


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def normalize_priority(value: str) -> str:
    cleaned = value.strip().lower()
    if cleaned not in VALID_PRIORITIES:
        raise ValueError("Priority must be low, medium, or high")
    return cleaned


def normalize_due_date(value: str) -> str:
    cleaned = value.strip()
    if not cleaned:
        return ""
    try:
        date.fromisoformat(cleaned)
    except ValueError as exc:
        raise ValueError("Due date must be a valid YYYY-MM-DD date") from exc
    return cleaned


def normalize_category(value: str) -> str:
    cleaned = value.strip()
    if len(cleaned) > 30:
        raise ValueError("Category too long (max 30 characters)")
    return cleaned


class User(SQLModel, table=True):
    """Persistent user account."""

    __tablename__ = "users"

    id: int | None = SQLField(default=None, primary_key=True)
    email: str = SQLField(index=True, unique=True, max_length=255)
    full_name: str = SQLField(max_length=100)
    hashed_password: str = SQLField(max_length=255)
    created_at: datetime = SQLField(default_factory=utc_now)


class Task(SQLModel, table=True):
    """Persistent user-owned todo task."""

    __tablename__ = "tasks"

    id: int | None = SQLField(default=None, primary_key=True)
    owner_id: int = SQLField(foreign_key="users.id", index=True)
    title: str = SQLField(max_length=100)
    description: str = SQLField(default="", max_length=500)
    completed: bool = SQLField(default=False)
    priority: str = SQLField(default="medium", max_length=16)
    due_date: str = SQLField(default="", max_length=10)
    category: str = SQLField(default="", max_length=30)
    created_at: datetime = SQLField(default_factory=utc_now)
    updated_at: datetime = SQLField(default_factory=utc_now)


# --- Auth Schemas ---


class UserCreate(BaseModel):
    email: str
    full_name: str = Field(min_length=1, max_length=100)
    password: str = Field(min_length=6, max_length=128)

    @field_validator("email")
    @classmethod
    def validate_email(cls, v: str) -> str:
        cleaned = v.strip().lower()
        if not EMAIL_REGEX.match(cleaned):
            raise ValueError("Please enter a valid email address")
        return cleaned

    @field_validator("full_name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        cleaned = v.strip()
        if not cleaned:
            raise ValueError("Full name cannot be empty")
        return cleaned


class UserLogin(BaseModel):
    email: str
    password: str = Field(min_length=1, max_length=128)

    @field_validator("email")
    @classmethod
    def validate_email(cls, v: str) -> str:
        return v.strip().lower()


class UserRead(BaseModel):
    id: int
    email: str
    full_name: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserRead


# --- Task Schemas ---


class TaskCreate(BaseModel):
    title: str
    description: str = ""
    priority: str = "medium"
    due_date: str = ""
    category: str = ""

    @field_validator("title")
    @classmethod
    def validate_title(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Title cannot be empty")
        if len(v) > 100:
            raise ValueError("Title too long (max 100 characters)")
        return v

    @field_validator("description")
    @classmethod
    def validate_description(cls, v: str) -> str:
        if len(v) > 500:
            raise ValueError("Description too long (max 500 characters)")
        return v

    @field_validator("priority")
    @classmethod
    def validate_priority(cls, v: str) -> str:
        return normalize_priority(v)

    @field_validator("due_date")
    @classmethod
    def validate_due_date(cls, v: str) -> str:
        return normalize_due_date(v)

    @field_validator("category")
    @classmethod
    def validate_category(cls, v: str) -> str:
        return normalize_category(v)


class TaskUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    priority: str | None = None
    due_date: str | None = None
    category: str | None = None

    @field_validator("title")
    @classmethod
    def validate_title(cls, v: str | None) -> str | None:
        if v is None:
            return None
        if not v or not v.strip():
            raise ValueError("Title cannot be empty")
        if len(v) > 100:
            raise ValueError("Title too long (max 100 characters)")
        return v

    @field_validator("description")
    @classmethod
    def validate_description(cls, v: str | None) -> str | None:
        if v is None:
            return None
        if len(v) > 500:
            raise ValueError("Description too long (max 500 characters)")
        return v

    @field_validator("priority")
    @classmethod
    def validate_priority(cls, v: str | None) -> str | None:
        return normalize_priority(v) if v is not None else None

    @field_validator("due_date")
    @classmethod
    def validate_due_date(cls, v: str | None) -> str | None:
        return normalize_due_date(v) if v is not None else None

    @field_validator("category")
    @classmethod
    def validate_category(cls, v: str | None) -> str | None:
        return normalize_category(v) if v is not None else None


class TaskRead(BaseModel):
    id: int
    owner_id: int
    title: str
    description: str
    completed: bool
    priority: str
    due_date: str
    category: str
    created_at: datetime
    updated_at: datetime


class TaskStats(BaseModel):
    total: int
    completed: int
    incomplete: int
    overdue: int


class TaskListResponse(BaseModel):
    tasks: list[TaskRead]
    stats: TaskStats
    storage: str
