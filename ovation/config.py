from __future__ import annotations
import json
from dataclasses import dataclass
from pathlib import Path


@dataclass
class FontConfig:
    path: str
    size: int
    color: str
    outline_color: str
    outline_width: int
    line_spacing: int = 12


@dataclass
class HeaderConfig:
    font_size: int
    outline_color: str
    outline_width: int
    width: int
    height: int


@dataclass
class TierConfig:
    name: str
    color: str
    source: str
    data_file: str | None = None


@dataclass
class Config:
    column_width: int
    padding: int
    font: FontConfig
    header: HeaderConfig
    tiers: list[TierConfig]


def load(path: Path) -> Config:
    try:
        raw = json.loads(path.read_text())
    except FileNotFoundError:
        raise SystemExit(f"Config file not found: {path}")
    except json.JSONDecodeError as e:
        raise SystemExit(f"Config file is not valid JSON: {e}")

    try:
        return Config(
            column_width=raw["column_width"],
            padding=raw["padding"],
            font=FontConfig(**raw["font"]),
            header=HeaderConfig(**raw["header"]),
            tiers=[TierConfig(**t) for t in raw["tiers"]],
        )
    except KeyError as e:
        raise SystemExit(f"Config missing required field: {e}")
    except TypeError as e:
        raise SystemExit(f"Config has invalid field: {e}")
