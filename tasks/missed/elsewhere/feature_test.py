from fastapi.testclient import TestClient

from chat_gateway.delivery import DeliveryLog
from chat_gateway.inbox import Inbox
from chat_gateway.registry import load_registry
from chat_gateway.service import create_app

REGISTRY = """
identities:
  ops: {display: "Ops", mode: webhook, webhook_url_env: FEATURE_HOOK}
apps:
  feature: {key_env: FEATURE_KEY, identities: [ops]}
"""


def test_status_filter(tmp_path, monkeypatch):
    monkeypatch.setenv("FEATURE_KEY", "cgk_feature")
    p = tmp_path / "r.yaml"
    p.write_text(REGISTRY, encoding="utf-8")
    log = DeliveryLog()
    for i in range(6):
        log.record("feature", "notify", f"m{i}", "failed" if i < 3 else "delivered")
    client = TestClient(create_app(load_registry(p), Inbox(), {}, delivery_log=log))

    def titles(query):
        r = client.get(f"/v1/deliveries{query}", headers={"Authorization": "Bearer cgk_feature"})
        return [d["title"] for d in r.json()["deliveries"]]

    assert titles("") == [f"m{i}" for i in range(6)]
    assert titles("?status=failed") == ["m0", "m1", "m2"]
    assert titles("?status=failed&limit=2") == ["m1", "m2"]
