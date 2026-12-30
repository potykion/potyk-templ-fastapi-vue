from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ApiModel(BaseModel):
    """Базовая схема API: лишние поля во входе запрещены."""

    model_config = ConfigDict(extra="forbid")


class OrmModel(ApiModel):
    """Ответ API, который собирается из ORM через model_validate."""

    model_config = ConfigDict(extra="forbid", from_attributes=True)


class HealthResponse(ApiModel):
    status: Literal["ok"]


class LoginRequest(ApiModel):
    login: str = Field(min_length=1, description="Логин")
    password: str = Field(min_length=1, description="Пароль")

    @field_validator("login")
    @classmethod
    def strip_login(cls, value: str) -> str:
        login = value.strip()
        if not login:
            raise ValueError("Логин обязателен")
        return login


class AuthUser(OrmModel):
    id: int
    login: str
    is_admin: bool = Field(default=False, description="Админ")


class LoginResponse(ApiModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"  # noqa: S105
    user: AuthUser


class TokenPayload(ApiModel):
    """Проверенные claims JWT после decode."""

    sub: str
    login: str
    exp: int

    @field_validator("sub")
    @classmethod
    def sub_is_user_id(cls, value: str) -> str:
        if not value.isdigit():
            raise ValueError("Недействительный токен")
        return value


class AccessTokenClaims(ApiModel):
    """Claims до подписи JWT: exp ещё datetime, PyJWT сам переведёт в unix."""

    sub: str
    login: str
    exp: datetime


class Item(OrmModel):
    id: int
    title: str
    notes: str | None = None
    created_at: datetime


class ItemCreate(ApiModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    title: str = Field(min_length=1, max_length=255)
    notes: str | None = Field(default=None, max_length=4000)

    @field_validator("title")
    @classmethod
    def title_required(cls, value: str) -> str:
        if not value:
            raise ValueError("Название обязательно")
        return value

    @field_validator("notes")
    @classmethod
    def empty_notes_to_none(cls, value: str | None) -> str | None:
        return value or None


class ItemUpdate(ApiModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    title: str | None = Field(default=None, min_length=1, max_length=255)
    notes: str | None = Field(default=None, max_length=4000)

    @field_validator("title")
    @classmethod
    def title_required_if_set(cls, value: str | None) -> str | None:
        if value is None:
            return None
        if not value:
            raise ValueError("Название обязательно")
        return value

    @field_validator("notes")
    @classmethod
    def empty_notes_to_none(cls, value: str | None) -> str | None:
        return value or None


class ItemsResponse(ApiModel):
    items: list[Item]
    total: int
