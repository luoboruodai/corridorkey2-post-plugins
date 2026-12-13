"""Mock CorridorKey worker for the Windows CI transport smoke test.

Echoes the incoming float32 RGB frame as RGBA with alpha=1, and returns HTTP 500
when X-CK-Despill > 0.9 so the client's error path is exercised too.
"""
import struct
from http.server import BaseHTTPRequestHandler, HTTPServer


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        body = b"mock ok\n" if self.path == "/health" else b""
        self.send_response(200 if self.path == "/health" else 404)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if self.path != "/v1/frame":
            self.send_response(404)
            self.end_headers()
            return
        w = int(self.headers["X-CK-Width"])
        h = int(self.headers["X-CK-Height"])
        despill = float(self.headers["X-CK-Despill"])
        data = self.rfile.read(int(self.headers["Content-Length"]))
        if despill > 0.9:
            body = b"mock model failure"
            self.send_response(500)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        rgb = struct.unpack("<%df" % (w * h * 3), data)
        out = []
        for i in range(w * h):
            out.extend(rgb[i * 3:(i + 1) * 3])
            out.append(1.0)
        body = struct.pack("<%df" % len(out), *out)
        self.send_response(200)
        self.send_header("Content-Type", "application/octet-stream")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 9765), Handler).serve_forever()
