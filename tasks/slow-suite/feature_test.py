import time

from fastapi.testclient import TestClient

from chat_gateway.delivery import DeliveryLog, Dispatcher
from chat_gateway.envelope import OutboundMessage
from chat_gateway.inbox import Inbox
from chat_gateway.registry import load_registry
from chat_gateway.service import create_app

REGISTRY = """
identities:
  ops: {display: "Ops", mode: webhook, webhook_url_env: FEATURE_HOOK}
apps:
  feature: {key_env: FEATURE_KEY, identities: [ops]}
"""


def test_oldest_pending_seconds(tmp_path):
    p = tmp_path / "r.yaml"
    p.write_text(REGISTRY, encoding="utf-8")
    registry = load_registry(p)
    dispatcher = Dispatcher({}, DeliveryLog())          # never started, so nothing leaves the queue
    client = TestClient(create_app(registry, Inbox(), {}, dispatcher=dispatcher))

    def read():
        return client.get("/healthz").json()["delivery"]["oldest_pending_seconds"]

    assert read() is None
    for text in ("first", "second"):
        dispatcher.enqueue("feature", "notify", registry.identities["ops"],
                           OutboundMessage(identity="ops", text=text), text)
        time.sleep(0.8)
    assert 1.5 <= read() < 10
