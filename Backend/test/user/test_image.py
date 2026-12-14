from basic import BasicTestMethods
from request import request_register, auth_headers, request_user_create_image_profile, request_user_image_profile_by_id, request_user_image_profile_by_token, request_user_edit_image_profile



# ustawianie obrazku profilowego
def test_set_user_image_profile_correct(client, register_data):
    # ARRANGE
    register = request_register(client, register_data)
    token = register.json().get("access_token")
    headers = auth_headers(token)
    image = {"image": BasicTestMethods.get_image()}
    
    # ACT
    response = request_user_create_image_profile(client, headers, image)

    # ASSERT
    assert response.status_code == 201


# ustawianie nie obrazka lecz inny plik jako profilowe
def test_set_user_image_profile_incorrect(client, register_data):
    # ARRANGE
    register = request_register(client, register_data)
    token = register.json().get("access_token")
    headers = auth_headers(token)
    image = {"image": BasicTestMethods.get_image(name="test_image.txt")}
    
    # ACT
    response = request_user_create_image_profile(client, headers, image)

    # ASSERT
    assert response.status_code == 400


# pobranie obrazu profilu po id
def test_get_user_image_profile_correct(client, register_data):
    # ARRANGE
    register = request_register(client, register_data)
    token = register.json().get("access_token")
    headers = auth_headers(token)
    id = register.json().get("id")
    image = {"image": BasicTestMethods.get_image()}
    request_user_create_image_profile(client, headers, image)
    
    # ACT
    response = request_user_image_profile_by_id(client, id)

    # ASSERT
    assert response.status_code == 200


# pobranie obrazu profilu po zlym id
def test_get_user_image_profile_incorrect(client, register_data):
    # ARRANGE
    register = request_register(client, register_data)
    token = register.json().get("access_token")
    headers = auth_headers(token)
    id = -64
    image = {"image": BasicTestMethods.get_image()}
    request_user_create_image_profile(client, headers, image)
    
    # ACT
    response = request_user_image_profile_by_id(client, id)

    # ASSERT
    assert response.status_code == 404


# pobranie obrazu profilu po token
def test_get_user_image_profile_token_correct(client, register_data):
    # ARRANGE
    register = request_register(client, register_data)
    token = register.json().get("access_token")
    headers = auth_headers(token)
    image = {"image": BasicTestMethods.get_image()}
    request_user_create_image_profile(client, headers, image)
    
    # ACT
    response = request_user_image_profile_by_token(client, headers)

    # ASSERT
    assert response.status_code == 200


# pobranie obrazu profilu po zlym token
def test_get_user_image_profile_token_incorrect(client, register_data):
    # ARRANGE
    register = request_register(client, register_data)
    token = "incorrect_token"
    headers = auth_headers(token)
    image = {"image": BasicTestMethods.get_image()}
    request_user_create_image_profile(client, headers, image)
    
    # ACT
    response = request_user_image_profile_by_token(client, headers)

    # ASSERT
    assert response.status_code == 401


# edycja obrazka profilowego
def test_edit_user_image_profile_correct(client, register_data):
    # ARRANGE
    register = request_register(client, register_data)
    token = register.json().get("access_token")
    headers = auth_headers(token)
    image = {"image": BasicTestMethods.get_image()}
    request_user_create_image_profile(client, headers, image)
    edit_image = {"image": BasicTestMethods.get_image(is_edit=False)}
    
    # ACT
    response = request_user_edit_image_profile(client, headers, edit_image)

    # ASSERT
    assert response.status_code == 202


# niepoprawna edycja obrazka profilowego
def test_edit_user_image_profile_incorrect(client, register_data):
    # ARRANGE
    register = request_register(client, register_data)
    token = register.json().get("access_token")
    headers = auth_headers(token)
    image = {"image": BasicTestMethods.get_image()}
    request_user_create_image_profile(client, headers, image)
    edit_image = {"image": BasicTestMethods.get_image(name="test_image.txt")}
    
    # ACT
    response = request_user_edit_image_profile(client, headers, edit_image)

    # ASSERT
    assert response.status_code == 400