# SPDX-License-Identifier: BSD-2-Clause
import socket
import struct

from probe import main, port


def test():
    q = (
        struct.pack("!6H", 42, 256, 1, 0, 0, 0)
        + b"\x03www\x07example\x04test\0\0\1\0\1"
    )
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client:
        client.settimeout(1)
        client.sendto(q, ("127.0.0.1", port))
        packet = client.recv(1024)
    ident, flags, _, answers, _, _ = struct.unpack("!6H", packet[:12])
    assert (
        ident == 42
        and flags & 15 == 0
        and answers == 1
        and socket.inet_aton("192.0.2.10") in packet
    ), packet
    return True


def wait():
    # UDP has no connection handshake. Retry a dropped query during startup.
    try:
        return test()
    except TimeoutError:
        return False


main(test, wait)
