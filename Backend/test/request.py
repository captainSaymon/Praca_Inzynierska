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