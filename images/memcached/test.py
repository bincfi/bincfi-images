# SPDX-License-Identifier: BSD-2-Clause
import time
from concurrent.futures import ThreadPoolExecutor

from probe import connect, main, scenario


def test():
    def exchange(i):
        with connect() as s, s.makefile("rb") as f:
            key = f"test{i}"
            s.sendall(
                f"set {key} 0 0 1\r\n1\r\nreplace {key} 0 0 2\r\n40\r\nincr {key} 2\r\nget {key}\r\ndelete {key}\r\n".encode()
            )
            expect = f"STORED\r\nSTORED\r\n42\r\nVALUE {key} 0 2\r\n42\r\nEND\r\nDELETED\r\n".encode()
            assert f.read(len(expect)) == expect

    with ThreadPoolExecutor(4) as pool:
        list(pool.map(exchange, range(8)))
    with connect() as s, s.makefile("rb") as f:
        if scenario == "custom":
            s.sendall(b"stats settings\r\n")
            settings = dict(line.split()[1:3] for line in iter(f.readline, b"END\r\n"))
            assert settings[b"maxbytes"] == b"33554432"
        s.sendall(b"set short 0 1 1\r\nx\r\n")
        assert f.readline() == b"STORED\r\n"
        time.sleep(2)
        s.sendall(b"get short\r\n")
        assert f.readline() == b"END\r\n"


main(test)
