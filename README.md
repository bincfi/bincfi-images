# binCFI images

Build one hardened Linux amd64 image per service, independently of
[binCFI](https://github.com/bincfi/binCFI) releases and
[bincfi-eval](https://github.com/bincfi/bincfi-eval). This project consumes
published PyPI wheels. The catalog covers 17 applications.
Use disposable data for evaluation. Read the [security boundary](SECURITY.md).

## Pull a hardened image

Choose a service. Docker uses `:latest` when you omit the tag.

```sh
docker pull ghcr.io/bincfi/nginx
docker pull ghcr.io/bincfi/redis
docker pull ghcr.io/bincfi/valkey
docker pull ghcr.io/bincfi/memcached
```

Each service's `:latest` follows its most recent verified publication and
can change application versions. For a specific application version, use
a tag such as `ghcr.io/bincfi/redis:7.2.17`. To pin the exact image, copy
the digest reference from its [GitHub release](https://github.com/bincfi/bincfi-images/releases).

## Build a service locally

Use a Linux amd64 Docker host with Compose v2, Python 3.11 or newer,
Git and OpenSSL. Run from a checkout with Docker access. The first build
downloads the pinned upstream and observer images and builds the toolkit.

```sh
./bci list
./bci build nginx --bincfi 0.5.0
./bci verify nginx
./bci report nginx
docker run --rm -p 127.0.0.1:8080:80 bci-local/nginx:0.5.0
```

Visit [localhost](http://127.0.0.1:8080/). In an existing supported Compose
configuration, replace only the image reference. For a disposable example
with a fresh volume, run the following in this checkout.

```sh
export IMAGE=bci-local/redis:7.2.17-bincfi0.5.0
./bci build redis
./bci test redis
docker compose -p bci-redis72 -f images/redis/compose.yaml up -d
docker compose -p bci-redis72 -f images/redis/compose.yaml exec redis redis-cli ping
docker compose -p bci-redis72 -f images/redis/compose.yaml down
```

When IMAGE is unset, upstream examples use the original image tag and
reference examples use the local hardened build. The automated
comparison uses the **digest** in [catalog.toml](catalog.toml). The public
tag may move. Use `all` to select all implemented services. `test` and
`verify` run the same full comparison. A new build replaces the last local
build record for that service. `--upstream-tag` accepts one test tag for
one upstream service and still requires a matching entrypoint checksum.
Debian references use a fixed package recipe.
Other stable binCFI versions must provide compatible wheel assets.

## Coverage

| Service | Pinned upstream version | Mode | Status |
| --- | --- | --- | --- |
| [NGINX](images/nginx/README.md) | 1.30.9 | prewarm + deny | verified |
| [Redis](images/redis/README.md) | 7.2.17 | prewarm + deny | verified |
| [Valkey](images/valkey/README.md) | 9.1.5 | prewarm + deny | verified |
| [Memcached](images/memcached/README.md) | 1.6.47 | prewarm + deny | verified |
| [HAProxy](images/haproxy/README.md) | 3.2.31 | prewarm + deny | verified |
| [Apache](images/apache/README.md) | 2.4.72 | prewarm + deny | verified |
| [PostgreSQL](images/postgresql/README.md) | 17.12 | prewarm + deny | verified |
| [MySQL](images/mysql/README.md) | 8.4.13.1 | prewarm + deny | verified |
| [MariaDB](images/mariadb/README.md) | 11.4.14 | prewarm + deny | verified |
| [WordPress](images/wordpress/README.md) | 7.2 | prewarm + deny | verified |
| [Node.js](images/node/README.md) | 22.24.0 | prewarm + deny | verified |
| [BIND 9](images/bind9/README.md) | 9.20.30 | prewarm + deny | verified |
| [Unbound](images/unbound/README.md) | 1.26.3 | prewarm + deny | verified |
| [Squid](images/squid/README.md) | 6.13 | prewarm + deny | verified |
| [ImageMagick](images/imagemagick/README.md) | 7.1.1.43 | prewarm + deny | verified |
| [FastAPI example](images/pyapp/README.md) | 0.115.11 | prewarm + deny | verified |
| [OpenSSH](images/ssh/README.md) | 10.0p1 | prewarm + deny | verified |

The first eleven services use upstream images. The final six use Debian
reference builds with their own example configurations. See each service
guide for its startup command, supported workload and limitations.
Verified means the pinned service passed the documented tests. Public
availability requires a completed release and an anonymous pull.
Redis 7.4.12 remains available for local evaluation with archive uploads disabled.

Review the [compatibility contract](docs/compatibility.md),
[build and test design](docs/architecture.md),
[troubleshooting guide](docs/troubleshooting.md) and
[guide to adding images](docs/adding-an-image.md).

## Manual builds and distribution

Choose **Actions → Build and compare →
Run workflow**. Select `nginx,redis` or `all`. Each service gets its own
job, test report and SPDX inventory. Leave the version blank for the reviewed
PyPI pin. A pull request, push or binCFI release never starts an image build.
The separate [publication procedure](RELEASING.md) requires a reviewed source archive and environment approval.
See the [NGINX sources](https://github.com/bincfi/bincfi-images/releases/tag/nginx-1.30.9-sources-bincfi0.5.0-r1),
[Redis sources](https://github.com/bincfi/bincfi-images/releases/tag/redis-7.2.17-sources-bincfi0.5.0-r1) and
[Valkey and Memcached sources](https://github.com/bincfi/bincfi-images/releases/tag/valkey-9.1.5-memcached-1.6.47-sources-bincfi0.5.0-r1).

[Source archives for the 13 additional cloud services](https://github.com/bincfi/bincfi-images/releases/tag/cloud-sources-bincfi0.5.0-r1).
