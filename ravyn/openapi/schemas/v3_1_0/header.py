from pydantic import ConfigDict, Field, model_validator

from .parameter import Parameter


class Header(Parameter):
    """The Header Object follows the structure of the [Parameter
    Object](https://spec.openapis.org/oas/v3.1.0#parameterObject) with the
    following changes:

    1. `name` MUST NOT be specified, it is given in the corresponding `headers` map.
    2. `in` MUST NOT be specified, it is implicitly in `header`.
    3. All traits that are affected by the location MUST be applicable to a location of `header`
       (for example, [style](https://spec.openapis.org/oas/v3.1.0#parameterStyle)).
    """

    model_config = ConfigDict(
        extra="ignore",
        populate_by_name=True,
        json_schema_extra={
            "examples": [
                {
                    "description": "The number of allowed requests in the current period",
                    "schema": {"type": "integer"},
                }
            ]
        },
    )
    name: str = Field(default="", json_schema_extra={"const": ""})
    param_in: str = Field(default="header", alias="in", json_schema_extra={"const": "header"})

    @model_validator(mode="after")
    def _validate_header_object(self) -> "Header":
        if self.name != "":
            raise ValueError("`name` must not be specified for a Header object.")
        if self.param_in != "header":
            raise ValueError("`in` must be `header` for a Header object.")
        return self
