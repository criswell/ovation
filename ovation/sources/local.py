from pathlib import Path


class LocalSource:
    def __init__(self, data_file: str) -> None:
        self._path = Path(data_file)

    def get_names(self) -> list[str]:
        if not self._path.exists():
            raise SystemExit(f"Data file not found: {self._path}")
        lines = self._path.read_text(encoding="utf-8").splitlines()
        return [line.strip() for line in lines if line.strip()]
