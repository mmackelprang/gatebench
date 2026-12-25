import pytest

from yoto_maker import updater
from yoto_maker.settings import _DEFAULTS, get_settings


class Release:
    def raise_for_status(self):
        pass

    def json(self):
        return {"tag_name": "v99.0.0", "assets": []}


@pytest.fixture
def calls(temp_config, monkeypatch):
    seen = []
    monkeypatch.setattr(updater.httpx, "get", lambda *a, **k: seen.append(a) or Release())
    updater._cache.update(ts=0.0, data=None)
    yield seen
    updater._cache.update(ts=0.0, data=None)


def test_on_by_default(calls):
    assert _DEFAULTS["check_for_updates"] is True
    assert updater.check_for_update()["update_available"] is True
    assert len(calls) == 1


def test_off_asks_nobody(calls):
    updater.check_for_update()
    get_settings().set("check_for_updates", False)
    for force in (False, True):
        info = updater.check_for_update(force=force)
        assert info["update_available"] is False and info["current"]
    assert len(calls) == 1
