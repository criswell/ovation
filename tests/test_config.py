import json
import pytest
from pathlib import Path
from ovation.config import load


@pytest.fixture
def valid_config_data():
    return {
        "column_width": 800,
        "padding": 60,
        "font": {
            "path": "font.ttf",
            "size": 48,
            "color": "#FFFFFF",
            "outline_color": "#000000",
            "outline_width": 3,
            "line_spacing": 12,
        },
        "header": {
            "font_size": 36,
            "outline_color": "#000000",
            "outline_width": 3,
            "width": 48,
            "height": 600,
        },
        "tiers": [
            {
                "name": "Bronze",
                "color": "#CD7F32",
                "source": "local",
                "data_file": "data/bronze.txt",
            }
        ],
    }


@pytest.fixture
def valid_config_file(tmp_path, valid_config_data):
    p = tmp_path / "ovation.json"
    p.write_text(json.dumps(valid_config_data))
    return p


def test_load_valid_config(valid_config_file):
    conf = load(valid_config_file)
    assert conf.column_width == 800
    assert conf.padding == 60
    assert conf.font.size == 48
    assert conf.font.line_spacing == 12
    assert conf.header.height == 600
    assert conf.header.outline_width == 3
    assert len(conf.tiers) == 1
    assert conf.tiers[0].name == "Bronze"
    assert conf.tiers[0].data_file == "data/bronze.txt"


def test_load_missing_file(tmp_path):
    with pytest.raises(SystemExit, match="not found"):
        load(tmp_path / "missing.json")


def test_load_invalid_json(tmp_path):
    p = tmp_path / "bad.json"
    p.write_text("this is not json {{{")
    with pytest.raises(SystemExit, match="not valid JSON"):
        load(p)


def test_load_missing_required_field(tmp_path):
    p = tmp_path / "bad.json"
    p.write_text(json.dumps({"column_width": 800}))
    with pytest.raises(SystemExit, match="missing or invalid field"):
        load(p)


def test_load_unknown_field_in_sub_object(tmp_path, valid_config_data):
    valid_config_data["font"]["typo_key"] = "oops"
    p = tmp_path / "bad.json"
    p.write_text(json.dumps(valid_config_data))
    with pytest.raises(SystemExit, match="missing or invalid field"):
        load(p)


def test_multiple_tiers(tmp_path, valid_config_data):
    valid_config_data["tiers"].append(
        {"name": "Gold", "color": "#FFD700", "source": "local", "data_file": "data/gold.txt"}
    )
    p = tmp_path / "ovation.json"
    p.write_text(json.dumps(valid_config_data))
    conf = load(p)
    assert len(conf.tiers) == 2
    assert conf.tiers[1].name == "Gold"
