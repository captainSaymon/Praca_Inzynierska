import pytest
from fastapi.testclient import TestClient

from basic import BasicTestMethods
from main import app




@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture
def register_data():
    generated_text: str = BasicTestMethods.create_random_characters(9)

    nickname = generated_text
    email = f"{nickname}@anonim.com"
    password = generated_text
    birthday="2000-01-01"
    return {"email": email, "nickname": nickname, "password": password, "birthday": birthday}