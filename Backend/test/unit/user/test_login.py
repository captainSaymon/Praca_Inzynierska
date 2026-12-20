from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from fastapi import HTTPException

from functions.security.password import create_hashed_password, verification_hashed_password
from functions.user.user import User
from schema.user.user import UserLoginDetailsSchema




def _fake_db(data):
    db = MagicMock()
    db.execute.return_value.scalars.return_value.first.return_value = data
    return db


def test_unit_login_success(monkeypatch):
    # ARRANGE
    fake_user = SimpleNamespace(id=0, nickname="userNicknameTest", password="passwordTest")
    fake_db = _fake_db(fake_user)
    response = MagicMock()
    data = UserLoginDetailsSchema(nickname="userNicknameTest", password="passwordTest")
    monkeypatch.setattr("functions.user.user.verification_hashed_password", lambda plain, hashed: True)
    monkeypatch.setattr("functions.user.user.create_acces_jwt", lambda id, nickname: "accessToken")
    monkeypatch.setattr("functions.user.user.create_refresh_jwt",lambda id, nickname: SimpleNamespace(refresh_token="refreshToken"))
    user_service = User(db=fake_db, data=data, response=response)
    cookie_mock = MagicMock()
    monkeypatch.setattr(user_service, "_set_cookie_refresh_token", cookie_mock)

    # ACT
    token = user_service.login()

    # ASSERT
    assert token == "accessToken"
    cookie_mock.assert_called_once_with("refreshToken")


def test_unit_login_user_not_found():
    # ARRANGE
    db = _fake_db(None)
    data = UserLoginDetailsSchema(nickname="userNicknameTest", password="passwordTest")
    user = User(db=db, data=data, response=MagicMock())

    # ACT
    with pytest.raises(HTTPException) as result:
        user.login()

    # ASSERT
    assert result.value.status_code == 404


def test_unit_login_wrong_password(monkeypatch):
    # ARRANGE
    fake_user = SimpleNamespace(nickname="userNicknameTest", password="passwordTest")
    db = _fake_db(fake_user)
    monkeypatch.setattr("functions.user.user.verification_hashed_password", lambda plain, hashed: False)
    data = UserLoginDetailsSchema(nickname="userNicknameTest", password="wrongPasswordTest")
    user = User(db=db, data=data, response=MagicMock())

    # ACT
    with pytest.raises(HTTPException) as result:
        user.login()

    # ASSERT
    assert result.value.status_code == 404


def test_unit_verification_hashed_password_correct():
    # ARRANGE & ACT
    hashed = create_hashed_password("passwordTest")

    # ASSERT
    assert verification_hashed_password("passwordTest", hashed) is True
    assert verification_hashed_password("wrongPasswordTest", hashed) is False