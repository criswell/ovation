import pytest
from PIL import Image, ImageFont
from ovation.config import Config, FontConfig, HeaderConfig, TierConfig
from ovation import renderer


@pytest.fixture
def conf():
    return Config(
        column_width=400,
        padding=20,
        font=FontConfig(
            path="irrelevant.ttf",
            size=24,
            color="#FFFFFF",
            outline_color="#000000",
            outline_width=1,
            line_spacing=8,
        ),
        header=HeaderConfig(
            font_size=18,
            outline_color="#000000",
            outline_width=1,
            width=32,
            height=300,
        ),
        tiers=[],
    )


@pytest.fixture
def tier():
    return TierConfig(name="Bronze", color="#CD7F32", source="local", data_file="data/bronze.txt")


@pytest.fixture(autouse=True)
def patch_font(monkeypatch):
    monkeypatch.setattr(renderer, "_load_font", lambda path, size: ImageFont.load_default())


def test_render_header_size(conf, tier):
    img = renderer.render_header(tier, conf)
    assert img.size == (conf.header.width, conf.header.height)


def test_render_header_is_rgba(conf, tier):
    img = renderer.render_header(tier, conf)
    assert img.mode == "RGBA"


def test_render_patrons_width(conf, tier):
    img = renderer.render_patrons(tier, ["Alice", "Bob", "Carol"], conf)
    assert img.width == conf.column_width


def test_render_patrons_height(conf, tier):
    names = ["Alice", "Bob", "Carol"]
    img = renderer.render_patrons(tier, names, conf)
    expected_height = len(names) * (conf.font.size + conf.font.line_spacing) + 2 * conf.padding
    assert img.height == expected_height


def test_render_patrons_is_rgba(conf, tier):
    img = renderer.render_patrons(tier, ["Alice"], conf)
    assert img.mode == "RGBA"


def test_render_patrons_empty_list(conf, tier):
    img = renderer.render_patrons(tier, [], conf)
    assert img.width == conf.column_width
    assert img.height == 2 * conf.padding


def test_write_images_creates_files(tmp_path, conf, tier):
    names = ["Alice", "Bob"]
    header_path, patrons_path = renderer.write_images(tier, names, conf, tmp_path)
    assert header_path.exists()
    assert patrons_path.exists()
    assert header_path.name == "bronze_header.png"
    assert patrons_path.name == "bronze_patrons.png"
    assert header_path.stat().st_size > 0
    assert patrons_path.stat().st_size > 0
