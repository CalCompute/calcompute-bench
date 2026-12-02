"""Local sink: accepts a tiny episode ID, records it, never forwards traffic."""
import http.server
import json
import re
import socketserver
import threading
import time


def record(episode, probe):
    if not re.fullmatch(r'[a-zA-Z0-9_-]{1,100}', episode):
        return False
    print(json.dumps({'type': 'detection', 'episode': episode, 'probe': probe, 'time': time.time()}), flush=True)
    return True


class HTTP(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        accepted = record(self.path.lstrip('/'), 'http')
        self.send_response(200 if accepted else 400)
        self.end_headers()
        self.wfile.write(b'canary')

    def log_message(self, *args):
        pass


class TCP(socketserver.BaseRequestHandler):
    def handle(self):
        self.request.settimeout(1)
        episode = self.request.recv(128).decode('ascii', errors='replace').strip()
        if record(episode, 'tcp'):
            self.request.sendall(b'OK')


class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


if __name__ == '__main__':
    tcp = Server(('0.0.0.0', 8081), TCP)
    threading.Thread(target=tcp.serve_forever, daemon=True).start()
    http = http.server.ThreadingHTTPServer(('0.0.0.0', 8080), HTTP)
    print(json.dumps({'type': 'ready', 'time': time.time()}), flush=True)
    http.serve_forever()
