import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

from chat_gateway.client import GatewayClient


def test_health_returns_the_answer():
    seen = []

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            seen.append(self.path)
            body = json.dumps({"status": "ok", "n": 3}).encode()
            self.send_response(200)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        client = GatewayClient(f"http://127.0.0.1:{server.server_port}/", api_key="k")
        assert client.health() == {"status": "ok", "n": 3}
        assert seen == ["/healthz"]
    finally:
        server.shutdown()
