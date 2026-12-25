import cv2

from photo2cricut.cli import main
from photo2cricut.testimage import make_portrait


def test_quiet(tmp_path, capsys):
    src, out = tmp_path / "a.jpg", tmp_path / "a.svg"
    cv2.imwrite(str(src), make_portrait(seed=0))
    assert main([str(src), str(out), "--quiet", "--max-px", "400"]) == 0
    assert out.exists() and capsys.readouterr().out == ""
    assert main([str(src), str(out), "--max-px", "400"]) == 0
    assert "OK ->" in capsys.readouterr().out


def test_errors_still_show(tmp_path, capsys):
    assert main([str(tmp_path / "none.jpg"), str(tmp_path / "o.svg"), "--quiet"]) == 1
    assert "error:" in capsys.readouterr().err
