# Ovation — Design Spec

**Date:** 2026-04-17
**Status:** Approved

## Overview

Ovation is a CLI tool that generates transparent PNG images for YouTube video end-credits. It produces one sideways header image and one scrolling patron-list image per configured tier. The header images are static elements in the video editor; the patron-list images scroll upward beside them.

The number of tiers is arbitrary — N tiers produces 2N images.

## Architecture

Option B: modular CLI with source abstraction.

```
ovation/
├── ovation/
│   ├── __init__.py
│   ├── cli.py           # Entry point (Click)
│   ├── config.py        # Load and validate JSON config
│   ├── renderer.py      # Image generation (Pillow)
│   └── sources/
│       ├── __init__.py
│       ├── base.py      # PatronSource protocol
│       ├── local.py     # Load names from plain text file
│       └── patreon.py   # Patreon API (Phase 2 — stub initially)
├── config/
│   └── example.json
├── data/                # Local patron name files (one per tier)
├── output/              # Generated images written here
├── docs/
│   └── superpowers/specs/
├── pyproject.toml
└── README.md
```

## Configuration

A single JSON file (default: `config/ovation.json`) controls all styling and tier definitions.

```json
{
  "column_width": 800,
  "padding": 60,
  "font": {
    "path": "path/to/font.ttf",
    "size": 48,
    "color": "#FFFFFF",
    "outline_color": "#000000",
    "outline_width": 3,
    "line_spacing": 12
  },
  "header": {
    "font_size": 36,
    "outline_color": "#000000",
    "outline_width": 3,
    "width": 48,
    "height": 600
  },
  "tiers": [
    {
      "name": "Bronze",
      "color": "#CD7F32",
      "source": "local",
      "data_file": "data/bronze.txt"
    },
    {
      "name": "Silver",
      "color": "#C0C0C0",
      "source": "local",
      "data_file": "data/silver.txt"
    },
    {
      "name": "Gold",
      "color": "#FFD700",
      "source": "local",
      "data_file": "data/gold.txt"
    }
  ]
}
```

**Field notes:**
- `column_width` — width in pixels of each patron list image
- `padding` — margin applied inside each image (all sides)
- `font` — controls patron name text rendering
- `font.outline_width` — stroke width in pixels (0 to disable)
- `font.line_spacing` — extra pixels between patron name lines (beyond font metrics)
- `header.outline_color` / `header.outline_width` — outline settings for the tier label text
- `header.width` — width of the rotated label strip image
- `header.height` — height of the header image; size to match viewport height in editor
- `tier.color` — color of that tier's sideways header label
- `tier.source` — `"local"` (Phase 1) or `"patreon"` (Phase 2)
- `tier.data_file` — path to plain text file, one patron name per line (used when source is `"local"`)

## Data Sources

### Protocol

```python
class PatronSource(Protocol):
    def get_names(self) -> list[str]: ...
```

All rendering code interacts only with this interface.

### Phase 1 — Local (`sources/local.py`)

Reads a plain text file. One name per line. Strips blank lines and surrounding whitespace.

### Phase 2 — Patreon API (`sources/patreon.py`)

Implements the same protocol. Fetches patron names via the Patreon API. Whether the API exposes patron lists needs to be verified during implementation; if it does not, a Patreon CSV export format will be investigated as an alternative.

`cli.py` is responsible for instantiating the correct source for each tier based on the `source` field (via `_make_source`). `config.py` handles only loading and validating the JSON config structure.

## Renderer

Uses **Pillow** (PIL). All images use RGBA mode (transparent background).

### `render_header(tier, config) -> Image`

- Canvas size: `header.width` × `header.height`, fully transparent
- Draws tier name centered using `header.font_size`, `tier.color`, and outline settings
- Rotates 90°
- Output: `output/{tier_name}_header.png`

### `render_patrons(tier, names, config) -> Image`

- Canvas size: `column_width` × dynamic height
- Height = `(len(names) × (font_size + line_spacing)) + (2 × padding)`
- Draws each name top-to-bottom using configured font, color, and outline
- Outline rendered via Pillow's native `stroke_width` / `stroke_fill` parameters
- Output: `output/{tier_name}_patrons.png`

## CLI

Built with **Click**.

```
ovation generate [OPTIONS]

Options:
  --config PATH       Path to config file  [default: config/ovation.json]
  --output-dir PATH   Where to write images  [default: output/]
  --source TEXT       Override source for all tiers: 'local' or 'patreon'
```

Pipeline on `ovation generate`:
1. Load and validate config
2. For each tier: instantiate source, fetch names
3. For each tier: render header image and patron list image
4. Write all images to output directory
5. Print summary (e.g. `Generated 6 images in output/`)

## Error Handling

Validate eagerly at startup before any rendering begins:
- Config file missing or malformed → clear error, exit
- Font file not found → error before rendering starts
- Data file missing for a tier → error naming the specific tier
- Output directory missing → create automatically

No silent failures.

## Testing

- Unit tests for `config.py`: valid config loads correctly; invalid config raises with useful message
- Unit tests for `sources/local.py`: names parsed correctly, blank lines stripped, missing file raises
- No automated tests for rendered image output — visual correctness verified by eye

## Target Resolution

- Primary: 1440p (2560×1440)
- Must remain readable at 1080p
- `column_width` and font sizes in config should be set for 1440p; scale down in editor for 1080p output

## Phased Delivery

- **Phase 1:** Local file source, full rendering pipeline, CLI
- **Phase 2:** Patreon API source (pending API capability investigation)
