import pytest
from pydantic import ValidationError

from ravyn.openapi.models import APIKey, HTTPBase, HTTPBearer, OAuth2, OAuthFlow, OpenIdConnect
from ravyn.openapi.schemas.v3_1_0.header import Header
from ravyn.openapi.schemas.v3_2_0.open_api import OpenAPI
from ravyn.openapi.schemas.v3_2_0.path_item import PathItem


def test_default_header_is_valid():
    header = Header()

    assert header.name == ""
    assert header.param_in == "header"


def test_header_rejects_name_and_location():
    with pytest.raises(ValidationError):
        Header(name="X")

    with pytest.raises(ValidationError):
        Header(**{"in": "query"})


def test_header_json_schema_keeps_constraints():
    schema = Header.model_json_schema()
    properties = schema["$defs"][schema["$ref"].split("/")[-1]]["properties"]

    assert properties["name"]["const"] == ""
    assert properties["in"]["const"] == "header"


@pytest.mark.parametrize(
    "factory",
    [
        lambda: APIKey(**{"in": "header"}),
        lambda: HTTPBase(),
        lambda: OAuth2(),
        lambda: OpenIdConnect(),
        lambda: HTTPBearer(scheme="basic"),
        lambda: OAuthFlow(scopes=None),
    ],
)
def test_required_security_fields_are_enforced(factory):
    with pytest.raises(ValidationError):
        factory()


def test_security_models_remain_mutable():
    scheme = HTTPBearer()
    scheme.scheme = "bearer"
    key = APIKey(**{"in": "header", "name": "X-Key"})
    key.name = "X-Other"

    assert key.name == "X-Other"


def test_openapi_32_webhooks_keep_query_operation():
    document = OpenAPI.model_validate(
        {
            "openapi": "3.2.0",
            "info": {"title": "t", "version": "1"},
            "webhooks": {
                "search": {"query": {"operationId": "q"}},
                "ref": {"$ref": "#/components/pathItems/x"},
            },
        }
    )

    assert document.webhooks is not None
    assert isinstance(document.webhooks["search"], PathItem)
    assert document.webhooks["search"].query is not None
