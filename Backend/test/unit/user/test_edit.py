import pytest

from types import SimpleNamespace
from unittest.mock import MagicMock
from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError

from functions.user.user import User
from schema.user.user import UsersUpdateDetailsSchema
from unit.basic import BasicTestUnitsMethods




def test_unit_edit_success(monkeypatch):
    # ARRANGE
    fake_user = SimpleNamespace(email="fakeEmail@proton.com", nickname="userNicknameTest", password="passwordTest", birthday="2000-01-01", description="testDescription")
    db = BasicTestUnitsMethods.fake_db(fake_user)
    response = MagicMock()
    data = UsersUpdateDetailsSchema(nickname="editData", password="editData")
    monkeypatch.setattr("functions.user.user.create_hashed_password", lambda password: True)
    user = User(db=db, data=data, response=response)

    # ACT
    result = user.edit()

    # ASSERT
    assert bool(result) is True


def test_unit_edit_email_wrong():
    # ARRANGE
    fake_user = SimpleNamespace(email="fakeEmail@proton.com", nickname="userNicknameTest", password="passwordTest", birthday="2000-01-01", description="testDescription")
    db = BasicTestUnitsMethods.fake_db(fake_user)
    response = MagicMock()
    data = UsersUpdateDetailsSchema(email="fakeEmailprotoncom")
    user = User(db=db, data=data, response=response)

    # ACT
    with pytest.raises(HTTPException) as result:
        user.edit()

    # ASSERT
    assert result.value.status_code == 422


def test_unit_edit_user_not_exist():
    # ARRANGE
    db = BasicTestUnitsMethods.fake_db(None)
    response = MagicMock()
    data = UsersUpdateDetailsSchema(email="fakeEmail@proton.com")
    user = User(db=db, data=data, response=response)

    # ACT
    with pytest.raises(HTTPException) as result:
        user.edit()

    # ASSERT
    assert result.value.status_code == 404


def test_unit_edit_user_duplicate_data():
    # ARRANGE
    fake_user = SimpleNamespace(email="fakeEmail@proton.com", nickname="userNicknameTest", password="passwordTest", birthday="2000-01-01", description="testDescription")
    db = BasicTestUnitsMethods.fake_db(fake_user)
    db.commit.side_effect = IntegrityError("edit_duplicate_data", None, Exception("nickname_duplicate"))
    response = MagicMock()
    data = UsersUpdateDetailsSchema(nickname="userNicknameTestDuplicate")
    user = User(db=db, data=data, response=response)

    # ACT
    with pytest.raises(HTTPException) as result:
        user.edit()

    # ASSERT
    assert result.value.status_code == 409