import json
import pytest
from pathlib import Path
from click.testing import CliRunner
from ovation.cli import main


@pytest.fixture
def config_file(tmp_path):
    data_file = tmp_path / "bronze.txt"
    data_file.write_text("Alice\nBob\n")
    config = {
        "column_width": 400,
        "padding": 20,
        "font": {
            "path": "font.ttf",
            "size": 24,
            "color": "#FFFFFF",
            "outline_color": "#000000",
            "outline_width": 1,
            "line_spacing": 8,
        },
        "header": {
            "font_size": 18,
            "outline_color": "#000000",
            "outline_width": 1,
            "width": 32,
            "height": 300,
        },
        "tiers": [
            {
                "name": "Bronze",
                "color": "#CD7F32",
                "source": "local",
                "data_file": str(data_file),
            }
        ],
    }
    p = tmp_path / "ovation.json"
    p.write_text(json.dumps(config))
    return p


@pytest.fixture(autouse=True)
def patch_write_images(monkeypatch, tmp_path):
    def fake_write(tier, names, conf, output_dir):
        output_dir.mkdir(parents=True, exist_ok=True)
        slug = tier.name.lower()
        h = output_dir / f"{slug}_header.png"
        p = output_dir / f"{slug}_patrons.png"
        h.touch()
        p.touch()
        return h, p

    monkeypatch.setattr("ovation.cli.write_images", fake_write)


def test_generate_exits_zero(config_file, tmp_path):
    runner = CliRunner()
    result = runner.invoke(main, ["generate", "--config", str(config_file), "--output-dir", str(tmp_path / "out")])
    assert result.exit_code == 0


def test_generate_prints_summary(config_file, tmp_path):
    runner = CliRunner()
    result = runner.invoke(main, ["generate", "--config", str(config_file), "--output-dir", str(tmp_path / "out")])
    assert "Generated 2 images" in result.output
    assert "Bronze" in result.output


def test_generate_missing_config(tmp_path):
    runner = CliRunner()
    result = runner.invoke(main, ["generate", "--config", str(tmp_path / "missing.json")])
    assert result.exit_code != 0


def test_source_override_local(config_file, tmp_path):
    runner = CliRunner()
    result = runner.invoke(
        main,
        ["generate", "--config", str(config_file), "--output-dir", str(tmp_path / "out"), "--source", "local"],
    )
    assert result.exit_code == 0


def test_patreon_source_gives_helpful_error(tmp_path):
    import json as _json
    config = {
        "column_width": 400,
        "padding": 20,
        "font": {"path": "f.ttf", "size": 24, "color": "#FFF", "outline_color": "#000", "outline_width": 1, "line_spacing": 8},
        "header": {"font_size": 18, "outline_color": "#000", "outline_width": 1, "width": 32, "height": 300},
        "tiers": [{"name": "Gold", "color": "#FFD700", "source": "patreon"}],
    }
    p = tmp_path / "ovation.json"
    p.write_text(_json.dumps(config))
    runner = CliRunner()
    result = runner.invoke(main, ["generate", "--config", str(p), "--output-dir", str(tmp_path / "out")])
    assert result.exit_code != 0
