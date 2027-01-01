# SPDX-License-Identifier: BSD-2-Clause
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread

from probe import main, port


class Origin(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"local fixture")


def test():
    with HTTPServer(("127.0.0.1", 0), Origin) as origin:
        origin.timeout = 6
        thread = Thread(target=origin.handle_request)
        thread.start()
        conn = HTTPConnection("127.0.0.1", port, timeout=5)
        conn.request("GET", f"http://127.0.0.1:{origin.server_port}/fixture")
        response = conn.getresponse()
        assert response.status == 200 and response.read() == b"local fixture"
        conn.close()
        thread.join(7)


main(test)
