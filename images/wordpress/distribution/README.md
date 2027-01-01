# Rebuild wordpress 7.2

Download wordpress-sources.tar from the source release. Check its SHA256SUMS
entry before extracting. In wordpress-sources run `sha256sum -c SHA256SUMS`.
The source inventory lists file digests, sizes and original locations.
The package inventory records binary name, version, source name and version. Unpack a package under packages/ using dpkg-source -x on its .dsc file. Install its build dependencies and run dpkg-buildpackage -b -uc -us in the extracted directory.

Use 8.4/trixie/apache/Dockerfile in docker-php.tar.gz for upstream build steps. The WordPress layer uses latest/php8.4/apache/Dockerfile in docker-wordpress.tar.gz.
Use the indicated upstream digest for the original environment.
For changes install your rebuilt packages into a derivative base and
update the catalog with publication disabled. binCFI.tar.gz contains the
rewriter sources. To modify it use `uv build --wheel` and adjust
lib/toolkit.py to use the local wheel. The pinned build uses PyPI.

Extract bincfi-images.tar.gz on a Linux amd64 Docker host with Compose v2,
Git, OpenSSL and Python 3.11 or newer. From the extracted repository run

```sh
git init
git add .
git -c user.name=Builder -c user.email=builder@example.org commit -m rebuild
./bci build wordpress
./bci verify wordpress
```

The preparation stage regenerates the loader and instrumented files.
Build timestamps, revisions and measurements can change.
