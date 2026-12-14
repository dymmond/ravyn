from typing import Any, Optional, Union

from pydantic import ConfigDict, field_validator

from ravyn.openapi.schemas.v3_1_0.open_api import OpenAPI as OpenAPI31

from .path_item import PathItem


class OpenAPI(OpenAPI31):
    """Root OpenAPI 3.2 document object."""

    openapi: str = "3.2.0"
    paths: Optional[dict[str, Union[PathItem, Any]]] = None

    model_config = ConfigDict(extra="ignore")

    @field_validator("webhooks", mode="before")
    @classmethod
    def _validate_webhooks(cls, value: Any) -> Any:
        """
        Webhook path items are validated as OpenAPI 3.2 `PathItem` objects so
        the `query` and `additionalOperations` fields are kept.
        """
        if not isinstance(value, dict):
            return value
        return {
            key: (
                PathItem.model_validate(item)
                if isinstance(item, dict) and set(item) != {"$ref"}
                else item
            )
            for key, item in value.items()
        }
