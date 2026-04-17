from __future__ import annotations
from pathlib import Path
import click
from ovation import config as cfg
from ovation.config import TierConfig
from ovation.renderer import write_images
from ovation.sources.base import PatronSource
from ovation.sources.local import LocalSource
from ovation.sources.patreon import PatreonSource


def _make_source(tier: TierConfig, source_override: str | None) -> PatronSource:
    source = source_override or tier.source
    if source == "local":
        if not tier.data_file:
            raise SystemExit(f"Tier '{tier.name}' has source='local' but no data_file configured.")
        return LocalSource(tier.data_file)
    if source == "patreon":
        return PatreonSource(tier.name)
    raise SystemExit(f"Unknown source '{source}' for tier '{tier.name}'.")


@click.group()
def main() -> None:
    """Generate patron credit images from a JSON config."""


@main.command()
@click.option("--config", "config_path", default="config/ovation.json", show_default=True, type=click.Path())
@click.option("--output-dir", default="output", show_default=True, type=click.Path())
@click.option("--source", default=None, type=click.Choice(["local", "patreon"]), help="Override source for all tiers.")
def generate(config_path: str, output_dir: str, source: str | None) -> None:
    """Generate patron credit images for all configured tiers."""
    conf = cfg.load(Path(config_path))
    out = Path(output_dir)
    count = 0

    for tier in conf.tiers:
        patron_source = _make_source(tier, source)
        try:
            names = patron_source.get_names()
        except NotImplementedError as exc:
            raise SystemExit(str(exc))
        header_path, patrons_path = write_images(tier, names, conf, out)
        click.echo(f"  {tier.name}: {header_path.name}, {patrons_path.name} ({len(names)} patrons)")
        count += 2

    click.echo(f"\nGenerated {count} images in {out}/")
