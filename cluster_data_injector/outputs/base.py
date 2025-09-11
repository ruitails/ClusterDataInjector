from __future__ import annotations

from typing import Protocol


class OutputTransport(Protocol):
    def publish(self, payload: str) -> None: ...


