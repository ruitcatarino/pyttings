# tests/circular_settings.py
from typing import Annotated

from pyttings import Settings
from pyttings.annotations import Calculated


def loop_a(settings: Settings) -> str:
    return settings.LOOP_B


def loop_b(settings: Settings) -> str:
    return settings.LOOP_A


LOOP_A: Annotated[str, Calculated(loop_a)]
LOOP_B: Annotated[str, Calculated(loop_b)]
