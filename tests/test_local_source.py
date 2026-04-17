import pytest
from ovation.sources.local import LocalSource


def test_get_names(tmp_path):
    f = tmp_path / "names.txt"
    f.write_text("Alice\nBob\nCarol\n")
    assert LocalSource(str(f)).get_names() == ["Alice", "Bob", "Carol"]


def test_strips_blank_lines(tmp_path):
    f = tmp_path / "names.txt"
    f.write_text("\nAlice\n\nBob\n\n")
    assert LocalSource(str(f)).get_names() == ["Alice", "Bob"]


def test_strips_surrounding_whitespace(tmp_path):
    f = tmp_path / "names.txt"
    f.write_text("  Alice  \n  Bob  \n")
    assert LocalSource(str(f)).get_names() == ["Alice", "Bob"]


def test_empty_file_returns_empty_list(tmp_path):
    f = tmp_path / "names.txt"
    f.write_text("")
    assert LocalSource(str(f)).get_names() == []


def test_missing_file_raises(tmp_path):
    source = LocalSource(str(tmp_path / "nonexistent.txt"))
    with pytest.raises(SystemExit, match="not found"):
        source.get_names()
