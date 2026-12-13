import pytest
from fastapi.testclient import TestClient

from main import app
from basic import BasicTestMethods
from schema.user.user import UserRegisterDetailsSchema, UserLoginDetailsSchema



@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c


# DEAFULT ARRANGE
@pytest.fixture
def register_data():
    generated_text: str = BasicTestMethods.create_random_characters(9)

    nickname = generated_text
    email = f"{nickname}@anonim.com"
    password = generated_text
    birthday="2000-01-01"
    return UserRegisterDetailsSchema(email=email, nickname=nickname, password=password, birthday=birthday)


def _request_register(client, data):
    return client.post("/user/register", json=data.model_dump(mode="json"))


def _request_login(client, data):
    return client.post("/user/login", json=data.model_dump(mode="json"))


def _request_logout(client):
    return client.post("/user/logout")






# poprawne zarejestrowanie
def test_register_correct(client, register_data):
    # ACT
    response = _request_register(client, register_data)
    token_data = response.json()

    # ASSERT
    assert response.status_code == 201
    assert "access_token" in token_data
    assert isinstance(token_data["access_token"], str)
    assert token_data.get("token_type", "").lower() == "bearer"


# bledna rejestracja z zlym formatem emial
def test_register_wrong_email(client, register_data):
    # ARRANGE
    data = register_data.model_copy(update={"email": "not_email_data"})

    # ACT
    response = _request_register(client, data)

    # ASSERT
    assert response.status_code == 422


# puste pole
def test_register_empty_field(client, register_data):
    # ARRANGE
    data = register_data.model_copy(update={"nickname": None})

    # ACT
    response = _request_register(client, data)

    # ASSERT
    assert response.status_code == 422


# uzytkownik istnieje
def test_register_where_user_exist(client, register_data):
    # ACT
    create_user = _request_register(client, register_data)
    create_same_user = _request_register(client, register_data)

    # ASSERT
    assert create_user.status_code == 201
    assert create_same_user.status_code == 400


# poprawne logowanie
def test_login_correct(client, register_data):
    # ARRANGE
    _request_register(client, register_data)
    user = UserLoginDetailsSchema(nickname=register_data.nickname, password=register_data.password)

    # ACT
    response = _request_login(client, user)
    token_data = response.json()

    # ASSERT
    assert response.status_code == 200
    assert "access_token" in token_data
    assert isinstance(token_data["access_token"], str)
    assert token_data.get("token_type", "").lower() == "bearer"


# bledne logowanie
def test_login_incorrect(client, register_data):
    # ARRANGE
    _request_register(client, register_data)
    user = UserLoginDetailsSchema(nickname="wrong_nickname", password=register_data.password)

    # ACT
    response = _request_login(client, user)
    # ASSERT
    assert response.status_code == 404


# poprawne wylogowanie
def test_logout_correct(client, register_data):
    # ARRANGE
    register_response = _request_register(client, register_data)
    token = register_response.cookies.get("refresh_token")

    # ACT
    response = _request_logout(client)

    # ASSERT
    assert response.status_code == 204
    set_cookie = response.headers.get("set-cookie", "")
    assert "refresh_token=" in set_cookie
    assert "Path=/user" in set_cookie
    assert ("Max-Age=0" in set_cookie) or ("expires=" in set_cookie.lower())