from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from fastapi import HTTPException

from functions.user.user import User
from schema.user.user import UserRegisterDetailsSchema
from unit.basic import BasicTestUnitsMethods




def test_unit_get_data_success():
    # ARRANGE
    fake_user = SimpleNamespace(email="fakeEmail@proton.com", nickname="userNicknameTest", password="passwordTest", birthday="2000-01-01")
    db = BasicTestUnitsMethods.fake_db(fake_user)
    response = MagicMock()
    user = User(db=db, data=fake_user, response=response)

    # ACT
    result = user.get_user()

    # ASSERT
    assert bool(result) is True


def test_unit_get_data_not_exist_user():
    # ARRANGE
    fake_user = SimpleNamespace(email="fakeEmail@proton.com", nickname="userNicknameTest", password="passwordTest", birthday="2000-01-01")
    db = BasicTestUnitsMethods.fake_db(None)
    response = MagicMock()
    user = User(db=db, data=fake_user, response=response)

    # ACT
    with pytest.raises(HTTPException) as exc_info:
            user.get_user()

    # ASSERT
    assert exc_info.value.status_code == 404