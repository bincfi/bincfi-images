# SPDX-License-Identifier: BSD-2-Clause
from http.client import HTTPConnection

from probe import main, port


def test():
    conn = HTTPConnection("127.0.0.1", port, timeout=5)
    conn.request("GET", "/wp-admin/setup-config.php")
    response = conn.getresponse()
    status, body = response.status, response.read()
    conn.close()
    assert status == 200 and b"WordPress" in body, (status, body[:100])


def wait():
    test()
    return True


main(test, wait)
