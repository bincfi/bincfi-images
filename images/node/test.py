# SPDX-License-Identifier: BSD-2-Clause
from http.client import HTTPConnection

from probe import main, port


def test():
    conn = HTTPConnection("127.0.0.1", port, timeout=5)
    conn.request("GET", "/square/7")
    response = conn.getresponse()
    status, body = response.status, response.read()
    conn.close()
    assert status == 200 and body == b"response-/square/7", (status, body[:100])


main(test)
