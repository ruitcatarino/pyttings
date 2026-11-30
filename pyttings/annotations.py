from typing import TYPE_CHECKING, Any, Callable

if TYPE_CHECKING:
    from pyttings.core import Settings


class Calculated:
    """Metadata marking an ``Annotated`` setting as calculated.

    The value comes from ``func``, which receives the settings object and can
    read other settings:

        def images_url(settings: Settings) -> str:
            return f"https://{settings.IMAGES_HOST}{settings.IMAGES_PATH}"

        IMAGES_URL: Annotated[str, Calculated(images_url)]

    Calculated settings cannot be set through environment variables.
    """

    def __init__(self, func: Callable[["Settings"], Any]) -> None:
        self.func = func

    def __call__(self, settings: "Settings") -> Any:
        return self.func(settings)

    @classmethod
    def from_annotated(cls, hint: Any) -> "Calculated | None":
        """Get the ``Calculated`` metadata from an ``Annotated`` hint, if any."""
        for metadata in getattr(hint, "__metadata__", ()):
            if isinstance(metadata, cls):
                return metadata
        return None
