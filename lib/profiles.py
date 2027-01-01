# SPDX-License-Identifier: BSD-2-Clause
"""Isolated integration workloads for the additional cloud services."""

import secrets
import tempfile
from pathlib import Path

from lib.build import out, run

DATABASES = {
    "postgresql": "POSTGRES_PASSWORD",
    "mysql": "MYSQL_ROOT_PASSWORD",
    "mariadb": "MARIADB_ROOT_PASSWORD",
}


def options(name, custom):
    if name in DATABASES:
        settings = {"environment": {DATABASES[name]: secrets.token_hex(16)}}
        if name != "postgresql":
            settings["environment"][name.upper() + "_DATABASE"] = "bci_test"
        if custom:
            settings["command"] = (
                ["-c", "max_connections=64"]
                if name == "postgresql"
                else ["--max-connections=64"]
            )
        return settings
    if name == "node":
        code = """const http = require('http'), z = require('zlib');
const server = http.createServer((req,res) => {
  res.end(z.gunzipSync(z.gzipSync('response-' + req.url)));
}).listen(8080, '127.0.0.1');
process.on('SIGTERM', () => server.close());"""
        return {
            "command": ["node", "-e", code] if not custom else ["-e", code],
            "user": "node" if custom else "0",
        }
    if name == "imagemagick":
        return {
            "stdin_open": True,
            "command": ["ppm:-", "-resize", "1x1", "txt:-"]
            if custom
            else ["ppm:-", "txt:-"],
        }
    if custom:
        return {
            "apache": {"command": ["httpd-foreground", "-D", "TESTING"]},
            "wordpress": {"environment": {"APACHE_SERVER_NAME": "localhost"}},
            "pyapp": {"environment": {"PYTHONUNBUFFERED": "1"}},
            "ssh": {
                "command": [
                    "/usr/sbin/sshd",
                    "-D",
                    "-e",
                    "-o",
                    "PasswordAuthentication=no",
                    "-o",
                    "PermitRootLogin=no",
                    "-o",
                    "LogLevel=VERBOSE",
                ]
            },
            "bind9": {
                "command": [
                    "/usr/sbin/named",
                    "-g",
                    "-u",
                    "bind",
                    "-n",
                    "1",
                    "-c",
                    "/etc/bind/named.conf",
                ]
            },
            "unbound": {
                "command": [
                    "/usr/sbin/unbound",
                    "-d",
                    "-p",
                    "-v",
                    "-c",
                    "/etc/unbound/unbound.conf",
                ]
            },
            "squid": {
                "command": [
                    "/usr/sbin/squid",
                    "-N",
                    "-d",
                    "1",
                    "-f",
                    "/etc/squid/squid.conf",
                ]
            },
        }.get(name, {})
    return {}


def fixtures(cid, name, custom):
    if name != "haproxy":
        return
    body = "custom" if custom else "default"
    with tempfile.TemporaryDirectory() as d:
        path = Path(d, "haproxy.cfg")
        path.write_text(f"""global
    nbthread 2
defaults
    mode http
    timeout connect 2s
    timeout client 5s
    timeout server 5s
frontend local
    bind 127.0.0.1:8080
    http-request return status 200 content-type text/plain string {body}
""")
        run("docker", "cp", str(path), cid + ":/usr/local/etc/haproxy/haproxy.cfg")


def sql(cid, name, custom, scenario):
    if name not in DATABASES:
        return
    if name == "postgresql":
        client = ["psql", "-U", "postgres", "-Atq", "-v", "ON_ERROR_STOP=1", "-c"]
        setting = "SHOW max_connections;"
    else:
        binary = "mysql" if name == "mysql" else "mariadb"
        client = [
            "sh",
            "-ec",
            f'MYSQL_PWD="${DATABASES[name]}" exec {binary} -NBr bci_test -e "$1"',
            "query",
        ]
        setting = "SELECT @@max_connections;"
    statement = (
        ""
        if scenario == "restart"
        else "CREATE TABLE bci_probe (v INT); INSERT INTO bci_probe VALUES (42);"
    )
    query = statement + "SELECT v FROM bci_probe;" + (setting if custom else "")
    actual = out("docker", "exec", cid, *client, query)
    if actual.splitlines() != (["42", "64"] if custom else ["42"]):
        raise ValueError("database query or restart persistence check failed")


def conversion(image, custom):
    # Exercise the same coder pipeline twice in independent one-shot processes.
    args = ["-size", "8x4", "xc:red"]
    if custom:
        args += ["-resize", "2x1!"]
    args += ["-format", "%wx%h", "info:"]
    result = out("docker", "run", "--network", "none", "--rm", image, *args)
    if result != ("2x1" if custom else "8x4"):
        raise ValueError("unexpected image dimensions")
