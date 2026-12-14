from basic import BasicTestMethods
from request import request_edit, request_register, auth_headers, request_user_create_image_profile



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