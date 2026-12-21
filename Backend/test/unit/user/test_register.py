from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from fastapi import HTTPException

from functions.user.user import User
from schema.user.user import UserRegisterDetailsSchema
from unit.basic import BasicTestUnitsMethods




def test_unit_register_success(monkeypatch):
    # ARRANGE
    db = BasicTestUnitsMethods.fake_db(None)
    response = MagicMock()
    data = UserRegisterDetailsSchema(email="fakeEmail@proton.com", nickname="userNicknameTest", password="passwordTest", birthday="2000-01-01")
    monkeypatch.setattr("functions.user.user.create_acces_jwt", lambda id, nickname: "accessToken")
    monkeypatch.setattr("functions.user.user.create_refresh_jwt",lambda id, nickname: SimpleNamespace(refresh_token="refreshToken"))
    user = User(db=db, data=data, response=response)
    cookie_mock = MagicMock()
    monkeypatch.setattr(user, "_set_cookie_refresh_token", cookie_mock)

    # ACT
    token = user.register()

    # ASSERT
    assert token == "accessToken"
    cookie_mock.assert_called_once_with("refreshToken")


def test_unit_register_user_was_created():
    # ARRANGE
    fake_user = SimpleNamespace(email="fakeEmail@proton.com", nickname="userNicknameTest", password="passwordTest", birthday="2000-01-01")
    db = BasicTestUnitsMethods.fake_db(fake_user)
    data = UserRegisterDetailsSchema(email="fakeEmail@proton.com", nickname="userNicknameTest", password="passwordTest", birthday="2000-01-01")
    user = User(db=db, data=data, response=MagicMock())

    # ACT
    with pytest.raises(HTTPException) as result:
        user.register()

    # ASSERT
    assert result.value.status_code == 400


def test_unit_register_user_wrong_email():
    # ARRANGE
    db = BasicTestUnitsMethods.fake_db(None)
    data = UserRegisterDetailsSchema(email="fakeEmailprotoncom", nickname="userNicknameTest", password="passwordTest", birthday="2000-01-01")
    user = User(db=db, data=data, response=MagicMock())

    # ACT
    with pytest.raises(HTTPException) as result:
        user.register()

    # ASSERT
    assert result.value.status_code == 422