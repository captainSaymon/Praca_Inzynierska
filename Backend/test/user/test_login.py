from request import request_login, request_logout, request_register



# poprawne logowanie
def test_login_correct(client, register_data):
    # ARRANGE
    request_register(client, register_data)
    user = {"nickname": register_data["nickname"], "password": register_data["password"]}

    # ACT
    response = request_login(client, user)
    token_data = response.json()

    # ASSERT
    assert response.status_code == 200
    assert "access_token" in token_data
    assert isinstance(token_data["access_token"], str)
    assert token_data.get("token_type", "").lower() == "bearer"


# bledne logowanie
def test_login_incorrect(client, register_data):
    # ARRANGE
    request_register(client, register_data)
    user = {"nickname": "wrong_nickname", "password": register_data["password"]}

    # ACT
    response = request_login(client, user)
    # ASSERT
    assert response.status_code == 404


# poprawne wylogowanie
def test_logout_correct(client, register_data):
    # ARRANGE
    register_response = request_register(client, register_data)
    cookies = register_response.headers.get("set-cookie")
    token = cookies.split("refresh_token=")[1].split(";")[0]

    # ACT
    response = request_logout(client)
    set_cookie = response.headers.get("set-cookie")

    # ASSERT
    assert response.status_code == 204
    assert token is not None
    assert "refresh_token=" in set_cookie
    assert "Path=/user" in set_cookie
    assert ("Max-Age=0" in set_cookie) or ("expires=" in set_cookie.lower())