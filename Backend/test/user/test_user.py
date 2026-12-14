from basic import BasicTestMethods
from request import request_edit, request_register, auth_headers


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