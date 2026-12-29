import jwt

from typing import Annotated
from fastapi import Depends, HTTPException, Response
from jwt.exceptions import InvalidTokenError
from datetime import datetime, timedelta, timezone
from fastapi.security import HTTPAuthorizationCredentials

from config import secret_key, algorithm, access_token_minutes, refresh_token_days
from schema.security.jwt import TokenResponseSchema, RefreshTokenRequestSchema
from bearer import bearer_scheme




# REFRESH & ACCESS TOKEN
def create_refresh_and_access_token(id_user: int, nickname: str, response: Response):
    access_token = _create_acces_jwt(id=id_user, nickname=nickname)
    refresh_token_data = _create_refresh_jwt(id=id_user, nickname=nickname)

    _set_cookie_refresh_token(refresh_token_data.refresh_token, response)

    return access_token, response


# ODSZYFROWANIE TOKENU JWT
def decode_validate_jwt(token: str, expected_type: str):
    try:
        payload = jwt.decode(token, secret_key, algorithm)
        sub: str | None = payload.get("sub")
        nickname: str | None = payload.get("nickname")
        type: str | None = payload.get("type")

        if sub is None or type != expected_type:
            raise HTTPException(status_code=401, detail="Nieprawidłowy lub wygasły token")

        return { "id": int(sub), "nickname": nickname }

    except (InvalidTokenError, ValueError):
        raise HTTPException(status_code=401, detail="Nieprawidłowy lub wygasły token")


# POBIERANIE Z TOKENU ID
def get_id_from_token(credentials: Annotated[HTTPAuthorizationCredentials, Depends(bearer_scheme)]):
    token = credentials.credentials
    result = decode_validate_jwt(token, 'access')

    return int(result.get("id"))







# USTAWIANIE CIASTECZEK
def _set_cookie_refresh_token(refresh_token: str, response: Response):
    return response.set_cookie(key="refresh_token", value=refresh_token, httponly=True, samesite="lax", secure=False, max_age=refresh_token_days * 24 * 60 * 60, path="/user")


# TWORZENIE TOKENU DOSTEPU JWT
def _create_acces_jwt(id: int, nickname: str):
    return _create_jwt(id, nickname, 'access', timedelta(minutes=int(access_token_minutes)))


# PRZEDLUZENIE TOKENU JWT
def _create_refresh_jwt(id: int, nickname: str):
    return _create_jwt(id, nickname, 'refresh', timedelta(days=int(refresh_token_days)), type_token=False)


# TWORZENIE TOKENU JWT
def _create_jwt(id: int, nickname: str, type: str, expires: timedelta, type_token: bool = True):
    expires += datetime.now(timezone.utc)
    payload = { "sub": str(id), "nickname": nickname, "type": type, "exp": expires}
    encoded_jwt = jwt.encode(payload, secret_key, algorithm)

    if type_token:
        return TokenResponseSchema(access_token=encoded_jwt, id=id)
    else:
        return RefreshTokenRequestSchema(refresh_token=encoded_jwt)