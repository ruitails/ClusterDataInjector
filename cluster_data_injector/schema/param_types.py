from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union


RichChoice = Union[str, int, float]


@dataclass
class ChoiceItem:
    label: str
    value: RichChoice


def normalize_choices(choices: Sequence[Union[str, int, float, Dict[str, Any]]]) -> List[ChoiceItem]:
    normalized: List[ChoiceItem] = []
    for item in choices:
        if isinstance(item, dict):
            label = str(item.get("label", item.get("value", "")))
            value = item.get("value")
            normalized.append(ChoiceItem(label=label, value=value))
        else:
            normalized.append(ChoiceItem(label=str(item), value=item))
    return normalized


