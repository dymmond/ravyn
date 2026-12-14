from ravyn import Gateway, Query, get
from ravyn.params import Cookie, Header
from ravyn.testclient import create_client


@get("/items/{item_id}")
def read_item(
    item_id: int,
    q: str = Query(default="x"),
    token: str = Header(value="t"),
    session: str = Cookie(value="s"),
) -> dict:
    return {}


def get_parameters() -> dict:
    with create_client(routes=[Gateway(handler=read_item)], enable_openapi=True) as client:
        response = client.get("/openapi.json")
    assert response.status_code == 200, response.text
    return {
        parameter["in"]: parameter
        for parameter in response.json()["paths"]["/items/{item_id}"]["get"]["parameters"]
    }


def test_non_query_parameters_do_not_define_query_only_keywords():
    parameters = get_parameters()

    for location in ("path", "header", "cookie"):
        assert "allowEmptyValue" not in parameters[location]
        assert "allowReserved" not in parameters[location]


def test_query_parameters_keep_query_keywords():
    query = get_parameters()["query"]

    assert query["allowEmptyValue"] is False
    assert query["allowReserved"] is False
