# NGINX 1.30.9

Unofficial modified build by the binCFI project. Not affiliated with,
endorsed or supported by the upstream project.

```sh
docker pull ghcr.io/bincfi/nginx
```

For the [Compose example](compose.yaml), set `IMAGE=ghcr.io/bincfi/nginx`
to use the published Linux amd64 build. See the [catalog](../../README.md)
for version and digest pinning.

For a local build, set IMAGE=bci-local/nginx:0.5.0.
Keep the official entrypoint and foreground command. Port 80 serves the
default site. Tests cover static files, ranges, conditional requests,
worker replacement on HUP, startup templates with environment substitution,
TLS on fixture port 8443 and reverse proxying to a local endpoint. The TLS
fixture uses a temporary self-signed certificate. Extra dynamic modules
and custom worker users require separate testing.

The image adds [notices](distribution/notices/README.md) under
`/usr/share/doc/bincfi-images`. See the [source inventory](distribution/sources.tsv)
and [rebuild guide](distribution/README.md). To assemble a source archive
from a clean checkout of the reviewed recipe, run

```sh
mkdir -p build
python3 -m lib.nginx_sources build/source-cache build/nginx-sources.tar
```
