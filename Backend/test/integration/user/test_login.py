from request import request_login, request_logout



# poprawne logowanie
def test_login_correct(client, user_test):
    # ARRANGE
    user=user_test

    # ACT
    response = request_login(client, user)
    token_data = response.json()

    # ASSERT
    assert response.status_code == 200
    assert "access_token" in token_data
    assert isinstance(token_data["access_token"], str)
    assert token_data.get("token_type", "").lower() == "bearer"


# bledne logowanie
def test_login_incorrect(client, user_test):
    # ARRANGE
    user = {"nickname": "wrong_nickname", "password": user_test["password"]}

    # ACT
    response = request_login(client, user)
    # ASSERT
    assert response.status_code == 404


# poprawne wylogowanie
def test_logout_correct(client, user_test):
    # ARRANGE
    response = request_login(client, user_test)
    cookies = response.headers.get("set-cookie")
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