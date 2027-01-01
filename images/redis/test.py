# SPDX-License-Identifier: BSD-2-Clause
from probe import connect, main, scenario


def test():
    with connect() as s, s.makefile("rb") as replies:

        def command(*args):
            data = f"*{len(args)}\r\n" + "".join(f"${len(a)}\r\n{a}\r\n" for a in args)
            s.sendall(data.encode())
            return replies.readline()

        if scenario == "custom":
            assert command("CONFIG", "GET", "appendonly") == b"*2\r\n"
            assert [replies.readline() for _ in range(4)] == [
                b"$10\r\n",
                b"appendonly\r\n",
                b"$3\r\n",
                b"yes\r\n",
            ]
        if scenario == "restart":
            assert command("GET", "n") == b"$2\r\n" and replies.readline() == b"44\r\n"
        assert command("SET", "n", "40") == b"+OK\r\n"
        assert command("INCRBY", "n", "2") == b":42\r\n"
        assert (
            command("EVAL", "return redis.call('INCR',KEYS[1])", "1", "n") == b":43\r\n"
        )
        assert command("MULTI") == b"+OK\r\n"
        assert command("INCR", "n") == b"+QUEUED\r\n"
        assert command("EXEC") == b"*1\r\n" and replies.readline() == b":44\r\n"
        assert command("SAVE") == b"+OK\r\n"


main(test)
