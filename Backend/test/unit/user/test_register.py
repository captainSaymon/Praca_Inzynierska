import pytest

from types import SimpleNamespace
from unittest.mock import MagicMock
from fastapi import HTTPException
from uuid import UUID

from functions.user.verification import VerificationAccount
from schema.user.user import UserRegisterDetailsSchema
from unit.basic import BasicTestUnitsMethods




def test_unit_register_success(monkeypatch):
    # ARRANGE
    db = BasicTestUnitsMethods.fake_db(None)
    response = MagicMock()
    cookie_mock = MagicMock()
    task = MagicMock()
    response.set_cookie = cookie_mock
    data = UserRegisterDetailsSchema(email="fakeEmail@proton.com", nickname="userNicknameTest", password="passwordTest", birthday="2000-01-01")
    monkeypatch.setattr("functions.user.verification.create_refresh_and_access_token", lambda user_id, nickname, resp: (resp.set_cookie("refreshToken"), ("accessToken", resp))[1])
    user = VerificationAccount(db=db, data=data, tasks=task, response=response)

    # ACT
    token = user.register()

    # ASSERT
    assert set(token.keys()) == {"verification_id"}
    UUID(token["verification_id"])


def test_unit_register_user_was_created():
    # ARRANGE
    fake_user = SimpleNamespace(email="fakeEmail@proton.com", nickname="userNicknameTest", password="passwordTest", birthday="2000-01-01")
    db = BasicTestUnitsMethods.fake_db(fake_user)
    data = UserRegisterDetailsSchema(email="fakeEmail@proton.com", nickname="userNicknameTest", password="passwordTest", birthday="2000-01-01")
    user = VerificationAccount(db=db, data=data, response=MagicMock())

    # ACT
    with pytest.raises(HTTPException) as result:
        user.register()

    # ASSERT
    assert result.value.status_code == 400


def test_unit_register_user_wrong_email():
    # ARRANGE
    db = BasicTestUnitsMethods.fake_db(None)
    data = UserRegisterDetailsSchema(email="fakeEmailprotoncom", nickname="userNicknameTest", password="passwordTest", birthday="2000-01-01")
    user = VerificationAccount(db=db, data=data, response=MagicMock())

    # ACT
    with pytest.raises(HTTPException) as result:
        user.register()

    # ASSERT
    assert result.value.status_code == 422