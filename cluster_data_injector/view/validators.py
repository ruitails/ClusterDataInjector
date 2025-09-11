from __future__ import annotations

import re
from typing import Optional


def validate_int(value: str, min_value: Optional[int] = None, max_value: Optional[int] = None) -> bool:
    if value == "":
        return True
    try:
        num = int(value)
    except ValueError:
        return False
    if min_value is not None and num < min_value:
        return False
    if max_value is not None and num > max_value:
        return False
    return True


def validate_float(value: str, min_value: Optional[float] = None, max_value: Optional[float] = None) -> bool:
    if value == "":
        return True
    try:
        num = float(value)
    except ValueError:
        return False
    if min_value is not None and num < min_value:
        return False
    if max_value is not None and num > max_value:
        return False
    return True


def validate_char(value: str, pattern: Optional[str] = None) -> bool:
    if value == "":
        return True
    if len(value) != 1:
        return False
    if pattern is None:
        return True
    return re.fullmatch(pattern, value) is not None


