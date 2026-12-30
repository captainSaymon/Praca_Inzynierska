from request import request_delete, request_refresh_token, request_login, auth_headers



# usuwanie uzytkownika
def test_delete_correct(client, user_test):
    # ARRANGE
    response = request_login(client, user_test)
    token = response.json().get("access_token")
    headers = auth_headers(token)
    delete_data = {"password": user_test["password"]}

    # ACT
    response = request_delete(client, delete_data, headers)

    # ASSERT
    assert response.status_code == 204


# odswiezanie tokenu
def test_refresh_token(client, user_test):
    # ARRANGE
    response = request_login(client, user_test)
    cookies = response.headers.get("set-cookie")
    token = cookies.split("refresh_token=")[1].split(";")[0]
    client.cookies.set("refresh_token", token, path="/user")

    # ACT
    response = request_refresh_token(client)
    token_data = response.json()

    # ASSERT
    assert response.status_code == 200
    assert "access_token" in token_data
    assert isinstance(token_data["access_token"], str)
    assert token_data.get("token_type", "").lower() == "bearer"
    assert "refresh_token=" in cookies
    assert "Path=/user" in cookies