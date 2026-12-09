from sqlalchemy.orm import Session, load_only
from sqlalchemy.exc import IntegrityError
from sqlalchemy import select
from fastapi import HTTPException, Response

from schema.user.user import UserLoginDetailsSchema, UsersUpdateDetailsSchema, UserDeleteDetailsSchema
from functions.security.password import create_hashed_password, verification_hashed_password
from database.model.user.users import UsersModel
from functions.security.token import create_acces_jwt, decode_validate_jwt, create_refresh_jwt

from config import refresh_token_days



# REJESTRACJA
def register(db: Session, data: UserLoginDetailsSchema, response: Response):
    # sprawdzanie czy nie ma uzytkownika z takim samym emialem czy nazwa
    result = db.execute(select(UsersModel).where((UsersModel.email == data.email) | (UsersModel.nickname == data.nickname))).scalars().first()

    if result:
        raise HTTPException(status_code=400, detail="Taki użytkownik już istnieje")

    # tworzenie uzytkowniika
    user = UsersModel(email=data.email, nickname=data.nickname, password=create_hashed_password(data.password), birthday=data.birthday)
    
    db.add(user)
    db.commit()
    db.refresh(user)

    token_result = create_acces_jwt(id=user.id, nickname=user.nickname)
    refresh_token_data = create_refresh_jwt(id=user.id, nickname=user.nickname)

    _set_cookie_refresh_token(refresh_token_data.refresh_token, response)

    return token_result




# LOGOWANIE
def login(db: Session, data: UserLoginDetailsSchema, response: Response):
    # sprawdzanie czy nazwa uzytkwonika jest w bazie
    user = db.execute(select(UsersModel).where((UsersModel.nickname == data.nickname))).scalars().first()

    if not user:
        raise HTTPException(status_code=404, detail="Taki użytkownik nie istnieje")


    # werifikacja hasla zahaszowanego
    result = verification_hashed_password(data.password, user.password)

    if not result:
        raise HTTPException(status_code=404, detail="Hasło niepoprawne")

    access_token = create_acces_jwt(id=user.id, nickname=user.nickname)
    refresh_token_data = create_refresh_jwt(id=user.id, nickname=user.nickname)

    _set_cookie_refresh_token(refresh_token_data.refresh_token, response)

    return access_token


def _set_cookie_refresh_token(refresh_token, response):
    response.set_cookie(key="refresh_token", value=refresh_token, httponly=True, samesite="lax", secure=False, max_age=refresh_token_days * 24 * 60 * 60, path="/user")



# DANE UZYTKOWNIKA
def get_user(db: Session, id: int):
    # sprawdzanie czy nazwa uzytkwonika jest w bazie
    user = db.execute(select(UsersModel).options(load_only(UsersModel.id, UsersModel.name, UsersModel.nickname, UsersModel.birthday, UsersModel.gender, UsersModel.description))
                      .where(UsersModel.id == id)).scalar_one_or_none()

    if not user:
        raise HTTPException(status_code=404, detail="Taki użytkownik nie istnieje")

    return user



# EDYCJA
def edit(db: Session, data: UsersUpdateDetailsSchema, id: int):
    # Sprawdzanie id
    user = db.get(UsersModel, id)
    if not user:
        raise HTTPException(status_code=404, detail="Nie znaleziono takiego użytkownika.")

    new_data = data.model_dump(exclude_unset=True)

    # zmiana hasla musi byc chaszowana
    if "password" in new_data:
        new_data["password"] = create_hashed_password(new_data["password"])

    for key, value in new_data.items():
        setattr(user, key, value)

    try:
        db.commit()
        db.refresh(user)
        return user
    
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Użytkownik o takim email/nazwie już istnieje")


# USUWANIE KONTA
def delete(db: Session, id: int, data: UserDeleteDetailsSchema):
    # Sprawdzanie id
    user = db.get(UsersModel, id)
    if not user:
        raise HTTPException(status_code=404, detail="Nie znaleziono takiego użytkownika.")

    # werifikacja hasla 
    result = verification_hashed_password(data.password, user.password)

    if not result:
        raise HTTPException(status_code=404, detail="Hasło niepoprawne")

    try:
        db.delete(user)
        db.commit()

    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Użytkownik o takim email/nazwie już istnieje")


# REFRESH TOKEN
def create_refresh_token(db, refresh_token: str):
    if not refresh_token:
        raise HTTPException(status_code=401, detail="Brak tokenu")

    data = decode_validate_jwt(refresh_token, "refresh")
    id = data["id"]
    user = get_user(db, id)

    access_token = create_acces_jwt(id, user.nickname)
    return access_token

