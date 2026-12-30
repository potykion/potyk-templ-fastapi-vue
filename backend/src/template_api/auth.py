from datetime import UTC, datetime, timedelta
from typing import Annotated

import bcrypt
import jwt
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt.exceptions import InvalidTokenError
from pydantic import ValidationError
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from template_api.config import settings
from template_api.db import get_db
from template_api.schemas import (
    AccessTokenClaims,
    AuthUser,
    LoginRequest,
    LoginResponse,
    TokenPayload,
)
from template_api.user_model import User

bearer_scheme = HTTPBearer(auto_error=False)

auth_router = APIRouter(prefix="/api/auth", tags=["auth"])


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("ascii")


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("ascii"))
    except ValueError:
        return False


def create_access_token(*, user_id: int, login: str) -> str:
    expire = datetime.now(UTC) + timedelta(minutes=settings.jwt_expire_minutes)
    claims = AccessTokenClaims(sub=str(user_id), login=login, exp=expire)
    encoded = jwt.encode(
        claims.model_dump(),
        settings.jwt_secret,
        algorithm=settings.jwt_algorithm,
    )
    return encoded if isinstance(encoded, str) else encoded.decode("ascii")


def decode_token_payload(token: str) -> TokenPayload:
    raw = jwt.decode(
        token,
        settings.jwt_secret,
        algorithms=[settings.jwt_algorithm],
    )
    return TokenPayload.model_validate(raw)


def _unauthorized(detail: str = "Требуется авторизация") -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=detail,
        headers={"WWW-Authenticate": "Bearer"},
    )


def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
    db: Annotated[Session, Depends(get_db)],
) -> User:
    if not settings.auth_required:
        user = db.scalar(select(User).order_by(User.id).limit(1))
        if user is not None:
            return user
        synthetic = User(
            id=0,
            login="test",
            password_hash=None,
            is_active=True,
        )
        return synthetic

    if credentials is None or credentials.scheme.lower() != "bearer":
        raise _unauthorized()

    token = credentials.credentials
    try:
        payload = decode_token_payload(token)
    except (InvalidTokenError, ValidationError) as exc:
        raise _unauthorized("Недействительный токен") from exc

    user = db.get(User, int(payload.sub))
    if user is None or not user.is_active:
        raise _unauthorized("Пользователь не найден")
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


def bootstrap_admin_user() -> None:
    """Создаёт первого пользователя из TEMPLATE_BOOTSTRAP_* если таблица пуста.

    Только при TEMPLATE_ENV=local. На prod (дефолт) admin не создаётся —
    даже если TEMPLATE_BOOTSTRAP_* заданы.
    """
    if settings.env != "local":
        return
    if not settings.bootstrap_login or not settings.bootstrap_password:
        return

    from template_api.db import get_session_factory

    session = get_session_factory()()
    try:
        count = session.scalar(select(func.count()).select_from(User)) or 0
        if count > 0:
            return
        session.add(
            User(
                login=settings.bootstrap_login,
                password_hash=hash_password(settings.bootstrap_password),
                is_admin=True,
            )
        )
        session.commit()
    finally:
        session.close()


@auth_router.post("/login", response_model=LoginResponse, operation_id="login")
def login(payload: LoginRequest, db: Annotated[Session, Depends(get_db)]) -> LoginResponse:
    user = db.scalar(select(User).where(User.login == payload.login))
    if (
        user is None
        or not user.is_active
        or user.password_hash is None
        or not verify_password(payload.password, user.password_hash)
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный логин или пароль",
        )
    token = create_access_token(user_id=user.id, login=user.login)
    return LoginResponse(
        access_token=token,
        user=AuthUser.model_validate(user),
    )


@auth_router.get("/me", response_model=AuthUser, operation_id="auth_me")
def auth_me(user: CurrentUser) -> AuthUser:
    return AuthUser.model_validate(user)


@auth_router.post("/logout", status_code=204, operation_id="logout")
def logout(_user: CurrentUser) -> None:
    # JWT stateless: клиент просто забывает токен. Эндпоинт — для симметрии API.
    return None
