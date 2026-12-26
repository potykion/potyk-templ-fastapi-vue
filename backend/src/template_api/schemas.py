from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    login: str = Field(min_length=1, description="Логин")
    password: str = Field(min_length=1, description="Пароль")


class AuthUser(BaseModel):
    id: int
    login: str
    is_admin: bool = Field(default=False, description="Админ")


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"  # noqa: S105
    user: AuthUser


class Item(BaseModel):
    id: int
    title: str
    notes: str | None = None
    created_at: str


class ItemCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    notes: str | None = Field(default=None, max_length=4000)


class ItemUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    notes: str | None = Field(default=None, max_length=4000)


class ItemsResponse(BaseModel):
    items: list[Item]
    total: int
