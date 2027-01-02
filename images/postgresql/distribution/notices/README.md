# postgresql 17.12 with binCFI 0.5.0

Unofficial modified build by the binCFI project. Not affiliated with,
endorsed or supported by the upstream project.
Product names are trademarks of their respective owners and only identify
the original software.
Postgres, PostgreSQL and the Slonik Logo are trademarks or registered
trademarks of the PostgreSQL Community Association of Canada.

This is a modified Linux amd64 distribution by the binCFI project.
Base image postgres:17-bookworm at `sha256:b05ed042e6779f57c6a9b67eb475035c254a7ac8b6dfb1280491aa5bd83da3b8`.
We adapted /usr/local/bin/docker-entrypoint.sh to launch /usr/lib/postgresql/17/bin/postgres under
/lib64/ld-bincfi64.so.2 and rewrote copies of the loader, application and
shared objects. See /var/lib/bincfi/meta and MODIFIED for details.

Original components retain their licenses and notices. See the adjacent
license files, /usr/share/doc and the package sources. See runtime.LICENSE
for the injected runtime and binCFI.LICENSE for the tools. You may modify
and rebuild the libraries under their licenses. See each license for
warranty exclusions. Repeat prewarming after changes.

[Source archive and rebuild instructions](https://github.com/bincfi/bincfi-images/releases/tag/cloud-sources-bincfi0.5.0-r1) for the pinned image.
Download postgresql-sources.tar and verify against SHA256SUMS.
