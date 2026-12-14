from pydantic import BaseModel

from ravyn import Gateway, post
from ravyn.testclient import create_client


class UserCreate(BaseModel):
    username: str


@post("/named")
def create_named(user: UserCreate) -> UserCreate:
    return user


@post("/data")
def create_data(data: UserCreate) -> UserCreate:
    return data


def test_data_parameter_accepts_flat_body():
    with create_client(routes=[Gateway(handler=create_data)]) as client:
        response = client.post("/data", json={"username": "x"})

    assert response.status_code == 201
    assert response.json() == {"username": "x"}


def test_other_name_expects_wrapped_body():
    with create_client(routes=[Gateway(handler=create_named)]) as client:
        response = client.post("/named", json={"user": {"username": "x"}})

    assert response.status_code == 201
    assert response.json() == {"username": "x"}


def test_flat_body_for_other_name_explains_expected_shape():
    with create_client(routes=[Gateway(handler=create_named)]) as client:
        response = client.post("/named", json={"username": "x"})

    assert response.status_code == 400
    error = response.json()["errors"][0]
    assert "user" in error
    assert "UserCreate" in error
    assert '{"user": {...}}' in error
