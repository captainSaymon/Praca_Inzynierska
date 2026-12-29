import pytest

from types import SimpleNamespace
from unittest.mock import MagicMock
from fastapi import HTTPException

from functions.security.password import create_hashed_password, verification_hashed_password
from functions.user.user import User
from schema.user.user import UserLoginDetailsSchema
from unit.basic import BasicTestUnitsMethods




def test_unit_login_success(monkeypatch):
    # ARRANGE
    fake_user = SimpleNamespace(id=0, nickname="userNicknameTest", password="passwordTest")
    db = BasicTestUnitsMethods.fake_db(fake_user)
    response = MagicMock()
    cookie_mock = MagicMock()
    response.set_cookie = cookie_mock
    data = UserLoginDetailsSchema(nickname="userNicknameTest", password="passwordTest")
    monkeypatch.setattr("functions.user.user.verification_hashed_password", lambda plain, hashed: True)
    monkeypatch.setattr("functions.user.user.create_refresh_and_access_token", lambda user_id, nickname, resp: (resp.set_cookie("refreshToken"), ("accessToken", resp))[1])
    user = User(db=db, data=data, response=response)

    # ACT
    token = user.login()

    # ASSERT
    assert token == "accessToken"
    cookie_mock.assert_called_once_with("refreshToken")


def test_unit_login_user_not_found():
    # ARRANGE
    db = BasicTestUnitsMethods.fake_db(None)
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
    db = BasicTestUnitsMethods.fake_db(fake_user)
    monkeypatch.setattr("functions.user.user.verification_hashed_password", lambda plain, hashed: False)
    data = UserLoginDetailsSchema(nickname="userNicknameTest", password="wrongPasswordTest")
    user = User(db=db, data=data, response=MagicMock())

    # ACT
    with pytest.raises(HTTPException) as result:
        user.login()

    # ASSERT
    assert result.value.status_code == 403


def test_unit_verification_hashed_password_correct():
    # ARRANGE & ACT
    hashed = create_hashed_password("passwordTest")

    # ASSERT
    assert verification_hashed_password("passwordTest", hashed) is True
    assert verification_hashed_password("wrongPasswordTest", hashed) is False