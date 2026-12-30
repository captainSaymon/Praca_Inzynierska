import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.engine import make_url

from basic import BasicTestMethods
from database.config.config import DATABASE_URL
from main import app, get_db, Base
from database.model.user.users import UsersModel
from functions.security.password import create_hashed_password





TEST_DB_URL = make_url(str(DATABASE_URL)).set(database="testmoviecheckdatabase")
engine = create_engine(TEST_DB_URL)
testDataBase = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="session", autouse=True)
def db_session():
    Base.metadata.create_all(bind=engine)
    try:
        yield
    finally:
        Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client():
    def override_get_db():
        db = testDataBase()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app) as c:
            yield c
    finally:
        app.dependency_overrides.pop(get_db, None)


@pytest.fixture(scope="function")
def user_test(db_session):
    generated_text: str = BasicTestMethods.create_random_characters(9)
    nickname = generated_text
    email = f"{nickname}@anonim.com"
    password = generated_text
    birthday="2000-01-01"

    with testDataBase() as db:
        db.add(UsersModel(email=email, nickname=nickname, password=create_hashed_password(generated_text), birthday=birthday))
        db.commit()
        
    return {"email": email, "nickname": nickname, "password": password, "birthday": birthday}
