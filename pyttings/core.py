import importlib
import os
from contextlib import contextmanager, suppress
from functools import cached_property
from typing import Any, Iterator, get_type_hints

from pyttings.annotations import Calculated, Validated
from pyttings.exceptions import SettingMisconfigured
from pyttings.type_converter import convert_and_validate

_MISSING = object()


class Settings:
    CONFIGURATION_KEYS = (
        "PYTTING_LAZY_LOAD",
        "PYTTING_ENV_PREFIX",
        "PYTTING_SETTINGS_MODULE",
        "PYTTING_CUSTOM_CLASS_METHOD_NAME",
    )

    def __init__(self, lazy_load: bool = False) -> None:
        """Initialize the settings manager."""
        self._settings_module: str = self._load_settings_module()
        self._env_prefix: str = os.getenv("PYTTING_ENV_PREFIX", "PYTTING_")
        self._calculating: list[str] = []
        self._cache: dict[str, Any] = {}
        if not lazy_load:
            self.load_settings()

    def _load_settings_module(self) -> str:
        """Get the settings module name from environment variable."""
        settings_module: str | None = os.getenv("PYTTING_SETTINGS_MODULE")
        if settings_module is None:
            raise ValueError(
                "'PYTTING_SETTINGS_MODULE' environment variable is not set.\n"
                "Please specify a settings module."
            )
        return settings_module

    @cached_property
    def _module(self):
        """Import and cache the settings module."""
        return importlib.import_module(self._settings_module)

    @cached_property
    def _type_hints(self) -> dict[str, Any]:
        """Get type hints from the settings module."""
        with suppress(ImportError, ValueError, TypeError):
            return get_type_hints(self._module)
        return {}

    @cached_property
    def _annotated_type_hints(self) -> dict[str, Any]:
        """Get type hints including ``Annotated`` metadata."""
        with suppress(ImportError, ValueError, TypeError):
            return get_type_hints(self._module, include_extras=True)
        return {}

    @cached_property
    def defaults(self) -> dict[str, Any]:
        """Get all uppercase attributes from the settings module as defaults."""
        return {
            key: getattr(self._module, key)
            for key in dir(self._module)
            if not key.startswith("__") and not key.endswith("__") and key.isupper()
        }

    @cached_property
    def _calculated_settings(self) -> dict[str, Calculated]:
        """Get settings annotated as calculated from other settings."""
        calculated = {}
        for name, hint in self._annotated_type_hints.items():
            if not name.isupper():
                continue
            metadata = Calculated.from_annotated(hint)
            if metadata is not None:
                calculated[name] = metadata
        return calculated

    @cached_property
    def _validated_settings(self) -> dict[str, Validated]:
        """Get settings annotated with a validation function."""
        validated = {}
        for name, hint in self._annotated_type_hints.items():
            if not name.isupper():
                continue
            metadata = Validated.from_annotated(hint)
            if metadata is not None:
                validated[name] = metadata
        return validated

    @cached_property
    def _annotation_only_settings(self) -> set[str]:
        """Get settings declared with a type annotation but no default value."""
        return {
            name
            for name in self._type_hints
            if name.isupper()
            and name not in self.defaults
            and name not in self._calculated_settings
        }

    def load_settings(self) -> dict[str, Any]:
        """Load all settings from environment variables that match the prefix.

        Values are cached in place as they are loaded, so calculated settings
        reading other settings reuse already computed values instead of
        computing them again.
        """
        for name in os.environ:
            if (
                name.startswith(self._env_prefix)
                and name not in self.CONFIGURATION_KEYS
            ):
                self._get_setting(name.removeprefix(self._env_prefix))
        for name in self.defaults:
            self._get_setting(name)
        for name in sorted(self._annotation_only_settings):
            self._get_setting(name)
        for name in sorted(self._calculated_settings):
            self._get_setting(name)
        return self._cache

    def _env_var_name(self, name: str) -> str:
        """Get the environment variable name for a setting."""
        return f"{self._env_prefix}{name}"

    def get_env_var(self, name: str) -> Any:
        """Get and convert environment variable for a setting.

        Returns ``_MISSING`` when the environment variable is not set, so a
        converted ``None`` value is not mistaken for a missing setting.
        """
        env_var_name = self._env_var_name(name)
        value = os.getenv(env_var_name)

        if value is None:
            return _MISSING

        if name in self._type_hints:
            expected_type = self._type_hints[name]
        elif name in self.defaults:
            expected_type = type(self.defaults[name])
        else:
            return value

        return convert_and_validate(name, value, expected_type)

    def _calculate(self, name: str, calculated: Calculated) -> Any:
        """Compute a calculated setting, guarding against circular references."""
        if name in self._calculating:
            chain = " -> ".join((*self._calculating, name))
            raise SettingMisconfigured(f"Circular calculated setting: {chain}.")

        self._calculating.append(name)
        try:
            return calculated(self)
        finally:
            self._calculating.pop()

    def _validate(self, name: str, value: Any) -> None:
        """Validate a setting, raising if its validation function returns False."""
        validated = self._validated_settings.get(name)
        if validated is not None and not validated(value):
            raise SettingMisconfigured(f"Setting {name} is misconfigured.")

    def load_setting(self, name: str) -> Any:
        """Load a single setting, computing calculated ones from other settings."""
        calculated = self._calculated_settings.get(name)
        if calculated is not None:
            env_var_name = self._env_var_name(name)
            if os.getenv(env_var_name) is not None:
                raise SettingMisconfigured(
                    f"Cannot set calculated setting {name} from {env_var_name}; "
                    f"it is derived from other settings."
                )
            return self._calculate(name, calculated)

        value: Any = self.get_env_var(name)
        if value is not _MISSING:
            return value
        if name in self.defaults:
            return self.defaults[name]
        if name in self._annotation_only_settings:
            raise SettingMisconfigured(
                f"Missing required setting: {name} "
                f"(set {self._env_var_name(name)} or define a default)."
            )
        raise AttributeError(
            f"'{self.__class__.__name__}' object has no attribute '{name}'"
        )

    @contextmanager
    def override(self, **overrides: Any) -> Iterator["Settings"]:
        """Temporarily override setting values, restoring them on exit.

        Calculated settings that are not overridden are recomputed from the
        overridden values the next time they are accessed. Validated settings
        are checked before the overrides are applied.
        """
        for name, value in overrides.items():
            self._validate(name, value)
        previous = self._cache
        self._cache = {**previous, **overrides}
        for name in self._calculated_settings:
            if name not in overrides:
                self._cache.pop(name, None)
        try:
            yield self
        finally:
            self._cache = previous

    def _get_setting(self, name: str) -> Any:
        """Get a setting, loading and validating it only once."""
        if name not in self._cache:
            value = self.load_setting(name)
            self._validate(name, value)
            self._cache[name] = value
        return self._cache[name]

    def __getattr__(self, name: str) -> Any:
        return self._get_setting(name)
