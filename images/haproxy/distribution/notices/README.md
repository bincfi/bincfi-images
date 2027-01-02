# haproxy 3.2.31 with binCFI 0.5.0

Unofficial modified build by the binCFI project. Not affiliated with,
endorsed or supported by the upstream project.
Product names are trademarks of their respective owners and only identify
the original software.

This is a modified Linux amd64 distribution by the binCFI project.
Base image haproxy:3.2-trixie at `sha256:8c2b495613c8d6181021046ed1d4601f1b0639706d83fbe3d90d77cac09ddd6a`.
We adapted /usr/local/bin/docker-entrypoint.sh to launch /usr/local/sbin/haproxy under
/lib64/ld-bincfi64.so.2 and rewrote copies of the loader, application and
shared objects. See /var/lib/bincfi/meta and MODIFIED for details.

Original components retain their licenses and notices. See the adjacent
license files, /usr/share/doc and the package sources. See runtime.LICENSE
for the injected runtime and binCFI.LICENSE for the tools. You may modify
and rebuild the libraries under their licenses. See each license for
warranty exclusions. Repeat prewarming after changes.

[Source archive and rebuild instructions](https://github.com/bincfi/bincfi-images/releases/tag/cloud-sources-bincfi0.5.0-r1) for the pinned image.
Download haproxy-sources.tar and verify against SHA256SUMS.
