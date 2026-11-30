from typing import TYPE_CHECKING, Any, Callable

if TYPE_CHECKING:
    from pyttings.core import Settings


class _SettingMetadata:
    """Shared behavior for ``Annotated`` setting metadata."""

    @classmethod
    def from_annotated(cls, hint: Any) -> Any | None:
        """Get this metadata from an ``Annotated`` hint, if any."""
        for metadata in getattr(hint, "__metadata__", ()):
            if isinstance(metadata, cls):
                return metadata
        return None


class Calculated(_SettingMetadata):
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


class Validated(_SettingMetadata):
    """Metadata marking an ``Annotated`` setting as validated.

    ``func`` receives the setting's value and returns ``True`` when it is
    correctly configured. A ``False`` result raises ``SettingMisconfigured``:

        PORT: Annotated[int, Validated(lambda port: 0 < port < 65536)] = 8000
    """

    def __init__(self, func: Callable[[Any], bool]) -> None:
        self.func = func

    def __call__(self, value: Any) -> bool:
        return self.func(value)
