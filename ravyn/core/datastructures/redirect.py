from typing import TYPE_CHECKING, Any, Type, Union

from lilya import status
from lilya.responses import RedirectResponse  # noqa
from pydantic import field_validator
from typing_extensions import Annotated, Doc

from ravyn.core.datastructures.base import ResponseContainer  # noqa
from ravyn.utils.enums import MediaType

if TYPE_CHECKING:  # pragma: no cover
    from ravyn.applications import Ravyn


class Redirect(ResponseContainer[RedirectResponse]):
    path: Annotated[
        str,
        Doc(
            """
            The url path to redirect.
            This should be in format of `/<str>`.

            Example: `/redirect-page`.
            """
        ),
    ]
    status_code: Annotated[
        Union[int, None],
        Doc(
            """
            The status code of the response.
            This should be in format of `int`.

            Example: `301`.
            """
        ),
    ] = status.HTTP_307_TEMPORARY_REDIRECT

    @field_validator("status_code")
    @classmethod
    def validate_status_code(cls, value: Union[int, None]) -> int:
        """A redirect must always carry an explicit status code."""
        if value is None:
            raise ValueError("The `status_code` of a `Redirect` cannot be None.")
        return value

    def to_response(
        self,
        headers: dict[str, Any],
        media_type: Union["MediaType", str],
        status_code: int,
        app: Type["Ravyn"],
    ) -> RedirectResponse:
        return RedirectResponse(
            headers=headers,
            status_code=status_code,
            url=self.path,
            background=self.background,
        )
