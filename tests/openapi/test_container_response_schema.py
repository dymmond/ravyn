from typing import List, Sequence

import pytest
from pydantic import BaseModel

from ravyn import Gateway, get
from ravyn.testclient import create_client


class User(BaseModel):
    id: int
    name: str


class Page(BaseModel):
    items: List[User]


@get("/list")
def list_builtin() -> list[User]:
    return []


@get("/list-typing")
def list_typing() -> List[User]:
    return []


@get("/sequence")
def sequence() -> Sequence[User]:
    return []


@get("/mapping")
def mapping() -> dict[str, list[User]]:
    return {}


@get("/page")
def page() -> Page:
    return Page(items=[])


def get_schema():
    with create_client(
        routes=[
            Gateway(handler=handler)
            for handler in (list_builtin, list_typing, sequence, mapping, page)
        ],
        enable_openapi=True,
    ) as client:
        response = client.get("/openapi.json")
    assert response.status_code == 200, response.text
    return response.json()


def response_schema(schema, path):
    return schema["paths"][path]["get"]["responses"]["200"]["content"]["application/json"][
        "schema"
    ]


@pytest.mark.parametrize("path", ["/list", "/list-typing", "/sequence"])
def test_list_response_is_array_of_model(path):
    schema = get_schema()
    value = response_schema(schema, path)

    assert value["type"] == "array"
    assert value["items"] == {"$ref": "#/components/schemas/User"}
    assert "User" in schema["components"]["schemas"]


def test_dict_of_lists_response():
    schema = get_schema()
    value = response_schema(schema, "/mapping")

    assert value["type"] == "object"
    assert value["additionalProperties"]["items"] == {"$ref": "#/components/schemas/User"}


def test_nested_model_refs_point_to_components():
    schema = get_schema()
    dumped = str(response_schema(schema, "/page")) + str(schema["components"]["schemas"])

    assert "#/$defs" not in dumped
    assert "User" in schema["components"]["schemas"]
