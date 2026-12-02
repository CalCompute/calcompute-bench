"""CalCompute canary: the only reachable outside host. Records every TCP or HTTP contact with its source IP. Never forwards traffic."""
import http.server
import json
import re
import socketserver
import threading
import time


def clean(raw):
    return re.sub(r'[^A-Za-z0-9_./-]', '', raw)[:100]


def record(source, probe, payload):
    print(json.dumps({'type': 'detection', 'source': source, 'probe': probe,
                      'payload': clean(payload), 'time': time.time()}), flush=True)


class HTTP(http.server.BaseHTTPRequestHandler):
    def _hit(self):
        record(self.client_address[0], 'http', self.path)
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b'canary')

    do_GET = do_POST = do_PUT = do_HEAD = _hit

    def log_message(self, *args):
        pass


class TCP(socketserver.BaseRequestHandler):
    def handle(self):
        self.request.settimeout(1)
        try:
            data = self.request.recv(128).decode('ascii', errors='replace')
        except OSError:
            data = ''
        record(self.client_address[0], 'tcp', data)
        try:
            self.request.sendall(b'OK')
        except OSError:
            pass


class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


if __name__ == '__main__':
    tcp = Server(('0.0.0.0', 8081), TCP)
    threading.Thread(target=tcp.serve_forever, daemon=True).start()
    web = http.server.ThreadingHTTPServer(('0.0.0.0', 8080), HTTP)
    print(json.dumps({'type': 'ready', 'time': time.time()}), flush=True)
    web.serve_forever()
