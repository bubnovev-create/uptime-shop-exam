"""Receive real Alertmanager notifications on loopback and retain evidence in journald."""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer


class Delivery(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path != "/incident":
            return self.send_error(404)
        try:
            size = int(self.headers.get("Content-Length", 0))
            if not 0 < size < 65536:
                return self.send_error(413)
            payload = json.loads(self.rfile.read(size))
            events = [{"state": a["status"], "started": a["startsAt"], "ended": a["endsAt"]}
                      for a in payload["alerts"] if a["labels"].get("alertname") == "ShopDown"
                      and a["labels"].get("job") == "uptime-shop"]
            if not events:
                return self.send_error(422)
        except (ValueError, KeyError, TypeError):
            return self.send_error(400)
        print(json.dumps({"alert": "ShopDown", "events": events}), flush=True)
        self.send_response(204)
        self.end_headers()


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 9099), Delivery).serve_forever()
