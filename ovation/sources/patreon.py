from __future__ import annotations


class PatreonSource:
    def __init__(self, tier_name: str) -> None:
        self._tier_name = tier_name

    def get_names(self) -> list[str]:
        raise NotImplementedError(
            f"The Patreon API source is not yet implemented (tier: '{self._tier_name}'). "
            "Set source='local' and provide a data_file in your config."
        )
