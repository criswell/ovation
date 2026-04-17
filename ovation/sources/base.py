from typing import Protocol


class PatronSource(Protocol):
    def get_names(self) -> list[str]: ...
