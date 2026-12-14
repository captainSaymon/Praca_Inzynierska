from request import request_register



# poprawne zarejestrowanie
def test_register_correct(client, register_data):
    # ACT
    response = request_register(client, register_data)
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
    response = request_register(client, data)

    # ASSERT
    assert response.status_code == 422


# puste pole
def test_register_empty_field(client, register_data):
    # ARRANGE
    data = {**register_data, "nickname": None}

    # ACT
    response = request_register(client, data)

    # ASSERT
    assert response.status_code == 422


# uzytkownik istnieje
def test_register_where_user_exist(client, register_data):
    # ACT
    create_user = request_register(client, register_data)
    create_same_user = request_register(client, register_data)

    # ASSERT
    assert create_user.status_code == 201
    assert create_same_user.status_code == 400