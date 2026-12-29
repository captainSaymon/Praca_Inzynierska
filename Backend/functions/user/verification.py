import secrets
import uuid
import re

from datetime import datetime, timezone, timedelta
from sqlalchemy import delete, update
from fastapi import HTTPException, Response
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from config import ATTEMPTS_MAX, CODE_KEY, COOLDOWN, SENDS_MAX, OTP_TIME
from functions.security.password import create_hashed_password, verification_hashed_password
from database.model.user.verified_account import VerificationModel
from database.model.user.users import UsersModel
from functions.SMTP.otp import send_smtp_otp
from functions.security.token import create_refresh_and_access_token



class VerificationAccount:
    def __init__(self, db, data, tasks = None, response: Response | None = None):
        self.db = db
        self.data = data
        self.tasks = tasks
        self.response = response


    def register(self):
        db = self.db
        data = self.data

        db.execute(delete(VerificationModel).where(VerificationModel.expires <= self._time()))
        db.commit()

        result = db.execute(select(UsersModel).where((UsersModel.email == data.email) | (UsersModel.nickname == data.nickname))).scalars().first()

        if result:
            raise HTTPException(status_code=400, detail="Taki użytkownik już istnieje")

        check_email = self._checking_email(data.email)
        if not check_email:
            raise HTTPException(status_code=422, detail="Zły format email")

        id = str(uuid.uuid4())
        code = self._generate_code()

        element = VerificationModel(id=id, email=data.email, nickname=data.nickname, password=create_hashed_password(data.password), birthday=data.birthday, code=create_hashed_password(code), code_expires=self._time() + timedelta(seconds=OTP_TIME))

        try:
            db.add(element)
            db.commit()
            db.refresh(element)

        except IntegrityError:
            db.rollback()
            raise HTTPException(status_code=409, detail="Rejestracja jest w toku")

        self.tasks.add_task(send_smtp_otp, data.email, code)
        return {"verification_id": id}


    def verification(self):
        db = self.db
        data = self.data
        element = db.get(VerificationModel, data.id)

        if not element:
            raise HTTPException(status_code=400, detail="Błędna weryifkacja konta")

        if self._time() > min(element.code_expires, element.expires):
            raise HTTPException(status_code=400, detail="Kod wygasł")

        result = db.execute(update(VerificationModel).where(VerificationModel.id == element.id, VerificationModel.attempts < ATTEMPTS_MAX).values(attempts=VerificationModel.attempts + 1))
        db.commit()

        if result.rowcount == 0:
            raise HTTPException(status_code=429, detail="Wygeneruj nowy kod ponieważ przekroczono ilość prób")

        db.refresh(element)

        if not verification_hashed_password(data.code, element.code):
            raise HTTPException(status_code=400, detail="Niepoprawny kod")

        user = UsersModel(email=element.email, nickname=element.nickname, password=element.password, birthday=element.birthday)
        
        try:
            db.add(user)
            db.delete(element)
            db.commit()

        except IntegrityError:
            db.rollback()
            raise HTTPException(status_code=409, detail="Taki użytkownik istnieje")


        user_id = db.execute(select(UsersModel.id).where((UsersModel.email == element.email) | (UsersModel.nickname == element.nickname))).scalars().first()
        access_token, response = create_refresh_and_access_token(user_id, element.nickname, self.response)

        return access_token


    def regenerate(self):
        db = self.db
        data = self.data
        time = self._time()
        element = db.get(VerificationModel, data.id)

        if not time or time > element.expires:
            raise HTTPException(status_code=400, detail="Zarejestruj się jeszcze raz")

        code = self._generate_code()
        result = db.execute(update(VerificationModel).where(VerificationModel.id == element.id, VerificationModel.send_count < SENDS_MAX, VerificationModel.code_expires <= time + timedelta(seconds=OTP_TIME - COOLDOWN))
                            .values(code=create_hashed_password(code), code_expires=time+timedelta(seconds=OTP_TIME), attempts=0, send_count=VerificationModel.send_count + 1))

        db.commit()

        if result.rowcount == 0:
            raise HTTPException(status_code=429, detail="Poczekaj chwilę")

        self.tasks.add_task(send_smtp_otp, element.email, code)







    # GENEROWANIE KODU WERYFIKACJI
    def _generate_code(self):
        return f"{secrets.randbelow(100000):05d}"


    # CZAS
    def _time(self):
        return datetime.now(timezone.utc)


    # SPRAWDZENIE FORMATU EMAIL
    def _checking_email(self, email):
        if not isinstance(email, str):
            return False

        checking = re.match(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$", email.strip())
        return bool(checking)