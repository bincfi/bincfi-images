# SPDX-License-Identifier: BSD-2-Clause
import http.client
import os
import signal
import ssl

from probe import main, retry, scenario, servers


def test():
    def get(path="/", headers=None, tls=False):
        if tls:
            client = http.client.HTTPSConnection(
                "127.0.0.1", 8443, timeout=4, context=ssl._create_unverified_context()
            )
        else:
            client = http.client.HTTPConnection("127.0.0.1", 80, timeout=4)
        client.request("GET", path, headers={"Host": "localhost", **(headers or {})})
        response = client.getresponse()
        data = response.read()
        client.close()
        return response, data

    r, data = get()
    assert r.status == 200 and data
    assert get(headers={"Range": "bytes=0-4"})[1] == data[:5]
    assert get(headers={"If-None-Match": r.getheader("ETag")})[0].status == 304
    if scenario == "custom":
        assert get("/proxy", tls=True)[1] == b"from-template"
    before = servers()
    assert len(before) > 1 and 1 in before, before
    os.kill(1, signal.SIGHUP)
    retry(
        lambda: (
            len(servers()) == len(before) and not (set(before) & set(servers()) - {1})
        )
    )
    assert get()[1] == data


main(test)
