# tests/settings/__init__.py
from decimal import Decimal
from typing import Annotated, Literal

from pyttings import Settings
from pyttings.annotations import Calculated, Validated
from tests.utils import ListOfInts, MultipleArgsCustomClass

# Annotation-only settings (no default; supplied via environment variables)
ONLY_ANNOTATED_INT: Annotated[int, Validated(lambda value: value > 0)]
ONLY_ANNOTATED_LIST: list[int]
ONLY_ANNOTATED_LITERAL_NONE: Literal[None]
ONLY_ANNOTATED_LITERAL_NONE_OR_A: Literal[None, "a"]
ONLY_ANNOTATED_OPTIONAL_INT: int | None


# Calculated settings (derived from other settings)
def images_port(settings: Settings) -> int:
    return settings.PORT


def debug_disabled(settings: Settings) -> bool:
    return not settings.DEBUG


IMAGES_HOST: str = "localhost"
IMAGES_PATH: str = "/images"
IMAGES_URL: Annotated[str, Calculated(lambda s: f"{s.IMAGES_HOST}{s.IMAGES_PATH}")]
IMAGES_PORT: Annotated[int, Calculated(images_port)]
DEBUG_DISABLED: Annotated[bool, Calculated(debug_disabled)]
DOUBLE_PORT: Annotated[
    int, Calculated(lambda s: s.PORT * 2), Validated(lambda port: port < 65536)
]
QUAD_PORT: Annotated[int, Calculated(lambda s: s.DOUBLE_PORT * 2)]


# Validated settings
def valid_port(port: int) -> bool:
    return 0 < port < 65536


# Type hinted settings
NONE_VALUE: None = None
DEBUG: bool = True
ENABLE_FEATURE: bool = False
PORT: Annotated[int, Validated(valid_port)] = 8000
DATABASE_URL: str = "sqlite:///db.sqlite3"
SECRET_KEY: str = "my-secret-key"
SOME_DICT: dict = {"a": "b", "c": "d"}
SOME_LIST: list = ["a", "b", "c"]
SOME_TUPLE: tuple = ("a", "b", "c")
SOME_SET: set = {"a", "b", "c"}
SOME_DECIMAL: Decimal = Decimal("1.0")
SOME_UNION_TYPE: dict | str = "some_str"
SOME_LITERAL: Literal["debug", "info", "warning"] = "info"
SOME_LITERAL_INT: Literal[1, 2, 3] = 1
SOME_LITERAL_MIXED: Literal["1", 2] = "1"
SOME_LITERAL_NONE: Literal[None, "a"] = "a"
SOME_OPTIONAL_INT: int | None = 1
SOME_STRICT_DICT: dict[str, str] = {"a": "b", "c": "d"}
SOME_STRICT_LIST: list[str] = ["a", "b", "c"]
SOME_CUSTOM_CLASS: ListOfInts = ListOfInts([1, 2, 3])
SOME_MULTIPLE_CUSTOM_CLASS: MultipleArgsCustomClass = MultipleArgsCustomClass(1, "2", 3)


# Type hintless settings
NO_TYPE_HINT_NONE = None
NO_TYPE_HINT_BOOL = True
NO_TYPE_HINT_INT = 1
NO_TYPE_HINT_FLOAT = 1.0
NO_TYPE_HINT_STR = "a"
NO_TYPE_HINT_DICT = {"a": "b", "c": "d"}
NO_TYPE_HINT_LIST = ["a", "b", "c"]
NO_TYPE_HINT_TUPLE = ("a", "b", "c")
NO_TYPE_HINT_SET = {"a", "b", "c"}
NO_TYPE_HINT_DECIMAL = Decimal("1.0")
