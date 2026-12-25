import cv2
import pytest

from photo2coloringbook import BookOptions, convert_book
from photo2coloringbook.cli import main
from photo2cricut.testimage import make_portrait


@pytest.fixture
def photos(tmp_path):
    folder = tmp_path / "photos"
    folder.mkdir()
    for i in range(3):
        cv2.imwrite(str(folder / f"p{i}.jpg"), make_portrait(seed=i))
    return folder


def test_stops_early(photos, tmp_path):
    out = str(tmp_path / "b.pdf")
    assert convert_book(str(photos), out, BookOptions(dpi=60, max_pages=2))["pages"] == 3
    assert convert_book(str(photos), out, BookOptions(dpi=60, max_pages=9))["pages"] == 4
    assert convert_book(str(photos), out, BookOptions(dpi=60))["pages"] == 4
    with pytest.raises(ValueError):
        convert_book(str(photos), out, BookOptions(dpi=60, max_pages=0))


def test_command_line(photos, tmp_path, capsys):
    assert main([str(photos), str(tmp_path / "c.pdf"), "--max-pages", "1"]) == 0
    assert "2 pages" in capsys.readouterr().out
