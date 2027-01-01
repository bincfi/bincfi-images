# Rebuild mysql 8.4.13.1

Download mysql-sources.tar from the source release. Check its SHA256SUMS
entry before extracting. In mysql-sources run `sha256sum -c SHA256SUMS`.
The source inventory lists file digests, sizes and original locations.
The inventory records name, binary version and source RPM. The two gpg-pubkey entries are key metadata. Use rpmbuild --rebuild on the matching source RPM under rpm/ on Oracle Linux 9.

Use 8.4/Dockerfile in docker-mysql.tar.gz for upstream build steps.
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
./bci build mysql
./bci verify mysql
```

The preparation stage regenerates the loader and instrumented files.
Build timestamps, revisions and measurements can change.
