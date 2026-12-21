import pytest

from types import SimpleNamespace
from unittest.mock import MagicMock
from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError

from functions.user.user import User
from schema.user.user import UserDeleteDetailsSchema
from unit.basic import BasicTestUnitsMethods




def test_unit_delete_account_success(monkeypatch):
    # ARRANGE
    fake_user = SimpleNamespace(id=0, nickname="userNicknameTest", password="passwordTest")
    db = BasicTestUnitsMethods.fake_db(fake_user)
    response = MagicMock()
    data = UserDeleteDetailsSchema(password="passwordTest")
    monkeypatch.setattr("functions.user.user.verification_hashed_password", lambda plain, hashed: True)
    user = User(db=db, data=data, response=response)

    # ACT
    result = user.delete()

    # ASSERT
    assert bool(result) is True


def test_unit_delete_account_password_wrong(monkeypatch):
    # ARRANGE
    fake_user = SimpleNamespace(id=0, nickname="userNicknameTest", password="passwordTest")
    db = BasicTestUnitsMethods.fake_db(fake_user)
    response = MagicMock()
    data = UserDeleteDetailsSchema(password="passwordTestWrong")
    monkeypatch.setattr("functions.user.user.verification_hashed_password", lambda plain, hashed: False)
    user = User(db=db, data=data, response=response)

    # ACT
    with pytest.raises(HTTPException) as result:
        user.delete()

    # ASSERT
    assert result.value.status_code == 403


def test_unit_delete_user_not_exsist():
    # ARRANGE
    db = BasicTestUnitsMethods.fake_db(None)
    response = MagicMock()
    data = UserDeleteDetailsSchema(password="passwordTestWrong")
    user = User(db=db, data=data, response=response)

    # ACT
    with pytest.raises(HTTPException) as result:
        user.delete()

    # ASSERT
    assert result.value.status_code == 404


def test_unit_delete_user_have_relations(monkeypatch):
    # ARRANGE
    fake_user = SimpleNamespace(id=0, nickname="userNicknameTest", password="passwordTest")
    db = BasicTestUnitsMethods.fake_db(fake_user)
    db.commit.side_effect = IntegrityError("delete_data", None, Exception("relation_user"))
    response = MagicMock()
    data = UserDeleteDetailsSchema(password="passwordTest")
    monkeypatch.setattr("functions.user.user.verification_hashed_password", lambda plain, hashed: True)
    user = User(db=db, data=data, response=response)

    # ACT
    with pytest.raises(HTTPException) as result:
        user.delete()

    # ASSERT
    assert result.value.status_code == 409