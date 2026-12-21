import re

from config import refresh_token_days

from sqlalchemy.orm import Session, load_only
from sqlalchemy.exc import IntegrityError
from sqlalchemy import select
from fastapi import HTTPException, Response

from schema.user.user import UserLoginDetailsSchema, UsersUpdateDetailsSchema, UserDeleteDetailsSchema
from functions.security.password import create_hashed_password, verification_hashed_password
from database.model.user.users import UsersModel
from functions.security.token import create_acces_jwt, decode_validate_jwt, create_refresh_jwt



class User:
    def __init__(self, db: Session, data: UserLoginDetailsSchema | UsersUpdateDetailsSchema | UserDeleteDetailsSchema | None = None, response: Response | None = None, id: int | None = None, refresh_token: str | None = None):
        self.db = db
        self.data = data
        self.response = response
        self.id = id
        self.refresh_token = refresh_token


    # REJESTRACJA
    def register(self):
        db = self.db
        data = self.data

        # sprawdzanie czy nie ma uzytkownika z takim samym emialem czy nazwa
        result = db.execute(select(UsersModel).where((UsersModel.email == data.email) | (UsersModel.nickname == data.nickname))).scalars().first()

        if result:
            raise HTTPException(status_code=400, detail="Taki użytkownik już istnieje")

        check_email = self._checking_email(data.email)
        if not check_email:
            raise HTTPException(status_code=422, detail="Zły format email")


        # tworzenie uzytkowniika
        user = UsersModel(email=data.email, nickname=data.nickname, password=create_hashed_password(data.password), birthday=data.birthday)
        
        db.add(user)
        db.commit()
        db.refresh(user)

        token_result = create_acces_jwt(id=user.id, nickname=user.nickname)
        refresh_token_data = create_refresh_jwt(id=user.id, nickname=user.nickname)

        self._set_cookie_refresh_token(refresh_token_data.refresh_token)

        return token_result
    

    # LOGOWANIE
    def login(self):
        db = self.db
        data = self.data

        # sprawdzanie czy nazwa uzytkwonika jest w bazie
        user = db.execute(select(UsersModel).where((UsersModel.nickname == data.nickname))).scalars().first()

        if not user:
            raise HTTPException(status_code=404, detail="Taki użytkownik nie istnieje")


        # werifikacja hasla zahaszowanego
        result = verification_hashed_password(data.password, user.password)

        if not result:
            raise HTTPException(status_code=403, detail="Hasło niepoprawne")

        access_token = create_acces_jwt(id=user.id, nickname=user.nickname)
        refresh_token_data = create_refresh_jwt(id=user.id, nickname=user.nickname)

        self._set_cookie_refresh_token(refresh_token_data.refresh_token)

        return access_token


    # DANE UZYTKOWNIKA
    def get_user(self):
        db = self.db

        # sprawdzanie czy nazwa uzytkwonika jest w bazie
        user = db.execute(select(UsersModel).options(load_only(UsersModel.id, UsersModel.name, UsersModel.nickname, UsersModel.birthday, UsersModel.gender, UsersModel.description))
                        .where(UsersModel.id == self.id)).scalar_one_or_none()

        if not user:
            raise HTTPException(status_code=404, detail="Taki użytkownik nie istnieje")

        return user


    # EDYCJA
    def edit(self):
        id = self.id
        db = self.db
        data = self.data

        if data.email is not None:
            check_email = self._checking_email(data.email)
            if not check_email:
                raise HTTPException(status_code=422, detail="Zły format email")
        
        # Sprawdzanie id
        user = db.execute(select(UsersModel).where(UsersModel.id == id)).scalar_one_or_none()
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
    def delete(self):
        db = self.db
        id = self.id
        data = self.data
        
        # Sprawdzanie id
        user = db.execute(select(UsersModel).where(UsersModel.id == id)).scalar_one_or_none()
        if not user:
            raise HTTPException(status_code=404, detail="Nie znaleziono takiego użytkownika.")

        # werifikacja hasla 
        result = verification_hashed_password(data.password, user.password)

        if not result:
            raise HTTPException(status_code=403, detail="Hasło niepoprawne")

        try:
            db.delete(user)
            db.commit()
            return True

        except IntegrityError:
            db.rollback()
            raise HTTPException(status_code=409, detail="Nie można usunąć użytkownika, istnieją z nim powiązane dane")












    # USTAWIANIE CIASTECZEK
    def _set_cookie_refresh_token(self, refresh_token):
        self.response.set_cookie(key="refresh_token", value=refresh_token, httponly=True, samesite="lax", secure=False, max_age=refresh_token_days * 24 * 60 * 60, path="/user")


    # SPRAWDZENIE FORMATU EMAIL
    def _checking_email(self, email):
        if not isinstance(email, str):
            return False

        checking = re.match(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$", email.strip())
        return bool(checking)
    

    # REFRESH TOKEN
    def create_refresh_token(self):
        if not self.refresh_token:
            raise HTTPException(status_code=401, detail="Brak tokenu")

        data = decode_validate_jwt(self.refresh_token, "refresh")
        self.id = data["id"]
        user = self.get_user()

        access_token = create_acces_jwt(self.id, user.nickname)
        return access_token

