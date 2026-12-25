import pytest
import uvicorn

from chat_gateway.__main__ import main


@pytest.mark.parametrize("value, host", [(None, "0.0.0.0"), ("", "0.0.0.0"), ("127.0.0.1", "127.0.0.1")])
def test_host(monkeypatch, tmp_path, value, host):
    seen = {}
    monkeypatch.setattr(uvicorn, "run", lambda app, **kw: seen.update(kw))
    monkeypatch.setenv("CHAT_GATEWAY_REGISTRY", "config/registry.example.yaml")
    monkeypatch.setenv("CHAT_GATEWAY_STATE_DIR", str(tmp_path / "state"))
    monkeypatch.setenv("CHAT_GATEWAY_INBOX_DIR", str(tmp_path / "inbox"))
    monkeypatch.setenv("CHAT_GATEWAY_PORT", "9123")
    if value is None:
        monkeypatch.delenv("CHAT_GATEWAY_HOST", raising=False)
    else:
        monkeypatch.setenv("CHAT_GATEWAY_HOST", value)
    assert main(["serve"]) == 0
    assert seen["host"] == host and seen["port"] == 9123
