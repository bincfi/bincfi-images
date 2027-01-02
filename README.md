# binCFI images

Build one hardened Linux amd64 image per service, independently of
[binCFI](https://github.com/bincfi/binCFI) releases and
[bincfi-eval](https://github.com/bincfi/bincfi-eval). This project consumes
published PyPI wheels. The catalog covers 17 applications.
Use disposable data for evaluation. Read the [security boundary](SECURITY.md).

These are unofficial modified builds by the binCFI project. They are not
affiliated with, endorsed or supported by the upstream projects. Report
problems with these images here, not upstream. See [trademarks](NOTICE.md#trademarks).

## Pull a hardened image

All 17 images are public on GHCR for Linux amd64. Each uses binCFI 0.5.0 with
prewarm + deny. No login is required. Omitting the tag selects `:latest`.

[Browse the 11 upstream images](#images-based-on-official-upstream-builds) or
[see the six Debian reference images](#debian-reference-images).

```sh
docker pull ghcr.io/bincfi/redis
docker run --rm ghcr.io/bincfi/node node --version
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

## Images based on official upstream builds

For the tested configurations, keep the upstream startup command, ports, environment and volumes. Follow the service link to check the limits before changing an existing deployment.

| Service guide | Version | Pull command | Configuration |
| --- | --- | --- | --- |
| [NGINX](images/nginx/README.md) | 1.30.9 | `docker pull ghcr.io/bincfi/nginx` | HTTP on port 80 |
| [Redis](images/redis/README.md) | 7.2.17 | `docker pull ghcr.io/bincfi/redis` | Redis 7.2 on port 6379 |
| [Valkey](images/valkey/README.md) | 9.1.5 | `docker pull ghcr.io/bincfi/valkey` | TCP 6379 |
| [Memcached](images/memcached/README.md) | 1.6.47 | `docker pull ghcr.io/bincfi/memcached` | TCP 11211 |
| [HAProxy](images/haproxy/README.md) | 3.2.31 | `docker pull ghcr.io/bincfi/haproxy` | Mount haproxy.cfg |
| [Apache HTTP Server](images/apache/README.md) | 2.4.72 | `docker pull ghcr.io/bincfi/apache` | Use httpd-foreground |
| [PostgreSQL](images/postgresql/README.md) | 17.12 | `docker pull ghcr.io/bincfi/postgresql` | Set POSTGRES_PASSWORD |
| [MySQL](images/mysql/README.md) | 8.4.13.1 | `docker pull ghcr.io/bincfi/mysql` | Set MYSQL_ROOT_PASSWORD |
| [MariaDB](images/mariadb/README.md) | 11.4.14 | `docker pull ghcr.io/bincfi/mariadb` | Set MARIADB_ROOT_PASSWORD |
| [WordPress](images/wordpress/README.md) | 7.2 | `docker pull ghcr.io/bincfi/wordpress` | Apache and PHP setup page |
| [Node.js](images/node/README.md) | 22.24.0 | `docker pull ghcr.io/bincfi/node` | V8 JIT enabled for Node |

## Debian reference images

These six images use example configurations from this project. Review the configuration and supply your own data before use.

| Service guide | Version | Pull command | Configuration |
| --- | --- | --- | --- |
| [BIND 9](images/bind9/README.md) | 9.20.30 | `docker pull ghcr.io/bincfi/bind9` | Authoritative example.test zone |
| [Unbound](images/unbound/README.md) | 1.26.3 | `docker pull ghcr.io/bincfi/unbound` | Local DNS zone |
| [Squid](images/squid/README.md) | 6.13 | `docker pull ghcr.io/bincfi/squid` | Local clients only |
| [ImageMagick](images/imagemagick/README.md) | 7.1.1.43 | `docker pull ghcr.io/bincfi/imagemagick` | Pass CLI arguments directly |
| [OpenSSH](images/ssh/README.md) | 10.0p1 | `docker pull ghcr.io/bincfi/ssh` | Listener only, no accounts provisioned |
| [FastAPI example](images/pyapp/README.md) | 0.115.11 | `docker pull ghcr.io/bincfi/pyapp` | Uvicorn on port 8000 |

Redis 7.4.12 remains available for local evaluation only. Node enables
V8 for its executable. Dynamically generated code is outside binCFI's checks.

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
