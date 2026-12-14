from fastapi.testclient import TestClient


def auth_headers(token: str):
    return {"Authorization": f"Bearer {token}"}


def request_register(client: TestClient, data: dict):
    return client.post("/user/register", json=data)


def request_login(client: TestClient, data: dict):
    return client.post("/user/login", json=data)


def request_logout(client: TestClient):
    return client.post("/user/logout")


def request_edit(client: TestClient, data: dict, headers: dict[str, str]):
    return client.patch("/user/edit", json=data, headers=headers)


def request_delete(client: TestClient, data: dict, headers: dict[str, str]):
    return client.request("DELETE", "/user/delete", json=data, headers=headers)


def request_refresh_token(client: TestClient):
    return client.post("/user/refresh/token")


def request_user_data_by_id(client: TestClient, user_id: int):
    return client.get(f"/user/{user_id}")


def request_user_data_by_token(client: TestClient, headers: dict[str, str]):
    return client.get("/user", headers=headers)


def request_user_create_image_profile(client: TestClient, headers: dict[str, str], image: dict):
    return client.post("/user/create/profile/image", headers=headers, files=image)


def request_user_image_profile_by_id(client: TestClient, user_id: int):
    return client.get(f"/user/{user_id}/profile/image")


def request_user_image_profile_by_token(client: TestClient, headers: dict[str, str]):
    return client.get(f"/user/profile/image", headers=headers)


def request_user_edit_image_profile(client: TestClient, headers: dict[str, str], image: dict):
    return client.patch("/user/edit/profile/image", headers=headers, files=image)