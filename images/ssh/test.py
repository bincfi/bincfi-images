# SPDX-License-Identifier: BSD-2-Clause
from probe import connect, main, retry, servers


def test():
    with connect() as client:
        assert client.recv(256).startswith(b"SSH-2.0-OpenSSH")
    return retry(lambda: len(servers()) == 1)


main(test, test)
