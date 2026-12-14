import pytest
from fastapi.testclient import TestClient

from main import app
from basic import BasicTestMethods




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
    return {"email": email, "nickname": nickname, "password": password, "birthday": birthday}


def _auth_headers(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def _request_register(client, data):
    return client.post("/user/register", json=data)


def _request_login(client, data):
    return client.post("/user/login", json=data)


def _request_logout(client):
    return client.post("/user/logout")


def _request_edit(client, data, headers):
    return client.patch("/user/edit", json=data, headers=headers)


def _request_delete(client, data, headers):
    return client.request("DELETE", "/user/delete", json=data, headers=headers)


def _request_refresh_token(client):
    return client.post("/user/refresh/token")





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
    data = {**register_data, "email": "not_email_data"}

    # ACT
    response = _request_register(client, data)

    # ASSERT
    assert response.status_code == 422


# puste pole
def test_register_empty_field(client, register_data):
    # ARRANGE
    data = {**register_data, "nickname": None}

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
    user = {"nickname": register_data["nickname"], "password": register_data["password"]}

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
    user = {"nickname": "wrong_nickname", "password": register_data["password"]}

    # ACT
    response = _request_login(client, user)
    # ASSERT
    assert response.status_code == 404


# poprawne wylogowanie
def test_logout_correct(client, register_data):
    # ARRANGE
    register_response = _request_register(client, register_data)
    cookies = register_response.headers.get("set-cookie")
    token = cookies.split("refresh_token=")[1].split(";")[0]

    # ACT
    response = _request_logout(client)
    set_cookie = response.headers.get("set-cookie")

    # ASSERT
    assert response.status_code == 204
    assert token is not None
    assert "refresh_token=" in set_cookie
    assert "Path=/user" in set_cookie
    assert ("Max-Age=0" in set_cookie) or ("expires=" in set_cookie.lower())


# edytowanie danych
def test_edit_user_data_correct(client, register_data):
    # ARRANGE
    register = _request_register(client, register_data)
    token = register.json().get("access_token")

    headers = _auth_headers(token)
    edit_data = {"nickname": BasicTestMethods.create_random_characters(6)}

    # ACT
    response = _request_edit(client, edit_data, headers)

    # ASSERT
    assert response.status_code == 202


# edytowanie bledne danych
def test_edit_user_data_incorrect(client, register_data):
    # ARRANGE
    register = _request_register(client, register_data)
    token = register.json().get("access_token")

    headers = _auth_headers(token)
    edit_data = {"email": BasicTestMethods.create_random_characters(9)}

    # ACT
    response = _request_edit(client, edit_data, headers)

    # ASSERT
    assert response.status_code == 422


# usuwanie uzytkownika
def test_delete_correct(client, register_data):
    # ARRANGE
    register = _request_register(client, register_data)
    token = register.json().get("access_token")
    headers = _auth_headers(token)
    delete_data = {"password": register_data["password"]}

    # ACT
    response = _request_delete(client, delete_data, headers)

    # ASSERT
    assert response.status_code == 204


# odswiezanie tokenu
def test_refresh_token(client, register_data):
    # ARRANGE
    register = _request_register(client, register_data)
    assert register.status_code == 201

    cookies = register.headers.get("set-cookie")
    token = cookies.split("refresh_token=")[1].split(";")[0]
    client.cookies.set("refresh_token", token, path="/user")

    # ACT
    response = _request_refresh_token(client)
    token_data = response.json()

    # ASSERT
    assert response.status_code == 200
    assert "access_token" in token_data
    assert isinstance(token_data["access_token"], str)
    assert token_data.get("token_type", "").lower() == "bearer"
    assert "refresh_token=" in cookies
    assert "Path=/user" in cookies