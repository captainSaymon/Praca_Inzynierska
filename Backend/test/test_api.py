from fastapi.testclient import TestClient

from main import app
from basic import BasicTestMethods
from schema.user.user import UserRegisterDetailsSchema



client = TestClient(app)

def test_new_register():
    # ARRANGE
    nickname = BasicTestMethods.create_random_characters(9)
    email = f"{nickname}@anonim.com"
    password = BasicTestMethods.create_random_characters(5)
    birthday="2000-01-01"
    data = UserRegisterDetailsSchema(email=email, nickname=nickname, password=password, birthday=birthday)

    # ACT
    response = client.post("/user/register", json=data.model_dump(mode="json"))
    token_data = response.json()

    # ASSERT
    assert response.status_code == 201
    assert "access_token" in token_data
    assert isinstance(token_data["access_token"], str)
    assert token_data.get("token_type", "").lower() == "bearer"

