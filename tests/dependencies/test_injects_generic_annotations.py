from typing import Annotated, Optional

import pytest
from pydantic import BaseModel

from ravyn import Gateway, Inject, Injects, get
from ravyn.testclient import create_client


class User(BaseModel):
    id: int
    username: str


def get_banned_users() -> dict[int, User]:
    return {1: User(id=1, username="arjun")}


def get_users() -> list[User]:
    return [User(id=1, username="arjun")]


@get("/dict")
def read_dict(banned_users: dict[int, User] = Injects()) -> list[str]:
    return [user.username for user in banned_users.values()]


@get("/dict-annotated")
def read_dict_annotated(banned_users: Annotated[dict[int, User], Injects()]) -> list[str]:
    return [user.username for user in banned_users.values()]


@get("/list")
def read_list(users: list[User] = Injects()) -> list[str]:
    return [user.username for user in users]


@get("/optional")
def read_optional(banned_users: Optional[dict[int, User]] = Injects()) -> int:
    return len(banned_users or {})


@pytest.mark.parametrize(
    "handler,path,expected",
    [
        (read_dict, "/dict", ["arjun"]),
        (read_dict_annotated, "/dict-annotated", ["arjun"]),
        (read_list, "/list", ["arjun"]),
        (read_optional, "/optional", 1),
    ],
)
def test_injects_with_generic_annotations(handler, path, expected):
    dependencies = {
        "banned_users": Inject(get_banned_users),
        "users": Inject(get_users),
    }

    with create_client(routes=[Gateway(handler=handler)], dependencies=dependencies) as client:
        response = client.get(path)

    assert response.status_code == 200, response.text
    assert response.json() == expected
