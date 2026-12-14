from basic import BasicTestMethods
from request import request_edit, request_register, auth_headers, request_user_data_by_id, request_user_data_by_token


# edytowanie danych
def test_edit_user_data_correct(client, register_data):
    # ARRANGE
    register = request_register(client, register_data)
    token = register.json().get("access_token")

    headers = auth_headers(token)
    edit_data = {"nickname": BasicTestMethods.create_random_characters(6)}

    # ACT
    response = request_edit(client, edit_data, headers)

    # ASSERT
    assert response.status_code == 202


# edytowanie bledne danych
def test_edit_user_data_incorrect(client, register_data):
    # ARRANGE
    register = request_register(client, register_data)
    token = register.json().get("access_token")

    headers = auth_headers(token)
    edit_data = {"email": BasicTestMethods.create_random_characters(9)}

    # ACT
    response = request_edit(client, edit_data, headers)

    # ASSERT
    assert response.status_code == 422


# dane uzytkownika po id
def test_get_user_data_by_id_correct(client, register_data):
    # ARRANGE
    register = request_register(client, register_data)
    data = register.json()
    user_id = data.get('id')
    
    # ACT
    response = request_user_data_by_id(client, user_id)

    # ASSERT
    assert response.status_code == 200
    assert response.json() is not None


# dane uzytkownika po blednym id
def test_get_user_data_by_id_incorrect(client):
    # ARRANGE
    user_id = -64
    
    # ACT
    response = request_user_data_by_id(client, user_id)

    # ASSERT
    assert response.status_code == 404


# dane uzytkownika po token
def test_get_user_data_by_token(client, register_data):
    # ARRANGE
    register = request_register(client, register_data)
    token = register.json().get("access_token")
    headers = auth_headers(token)
    
    # ACT
    response = request_user_data_by_token(client, headers)

    # ASSERT
    assert response.status_code == 200
    assert response.json() is not None


# dane uzytkownika po blednym id
def test_get_user_data_by_id_incorrect(client):
    # ARRANGE
    token = "wrong_token_jwt"
    headers = auth_headers(token)
    
    # ACT
    response = request_user_data_by_token(client, headers)

    # ASSERT
    assert response.status_code == 401