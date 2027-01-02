# FastAPI example 0.115.11

Unofficial modified build by the binCFI project. Not affiliated with,
endorsed or supported by the upstream project.

```sh
docker pull ghcr.io/bincfi/pyapp
```

For the [Compose example](compose.yaml), set `IMAGE=ghcr.io/bincfi/pyapp`
to use the published Linux amd64 build. See the [catalog](../../README.md)
for version and digest pinning.

Debian reference image. Uses the package and startup files in [base](base/Dockerfile).
The Linux amd64 build uses prewarm + deny. It protects `/usr/bin/python3.13`
through `/usr/local/bin/bci-entry`. Keep the supplied startup path. Initialization
scripts and other commands remain outside the protected server.

The Python 3.13 example runs Uvicorn as UID 65534. GET /square/7 uses SQLite and ORJSON and must return 49 with and without PYTHONUNBUFFERED. This is a reference application. Changing dependencies requires a new prewarm and verification.

Build and compare on a disposable Docker host from the repository root.

```sh
./bci build pyapp
./bci verify pyapp
IMAGE=bci-local/pyapp:0.5.0 docker compose -f images/pyapp/compose.yaml up
```

The [Compose example](compose.yaml) publishes no host ports.
See the [compatibility contract](../../docs/compatibility.md),
[prewarm list](prewarm.txt) and [source guide](distribution/README.md).
