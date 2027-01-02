# NGINX 1.30.9 with binCFI 0.5.0

Unofficial modified build by the binCFI project. Not affiliated with,
endorsed or supported by the upstream project.
Product names are trademarks of their respective owners and only identify
the original software.

This is a modified distribution by the binCFI project for Linux amd64.
For the modification date see the adjacent MODIFIED file. The base is
nginx:1.30-trixie at the digest in the image's org.opencontainers.image.base.digest
label. The original packages and their notices remain in the image.

We adapted the last server launch in /docker-entrypoint.sh. The upstream
initialization scripts come from nginx/docker-nginx (BSD 2-Clause).
We used binCFI to instrument copies of NGINX, the glibc loader and libraries
including glibc, libxcrypt, PCRE2, OpenSSL, zlib and Zstandard. The modified
loader lives at /lib64/ld-bincfi64.so.2. The store under /var/lib/bincfi
contains instrumented copies and metadata identifying the originals.

The original licenses continue to apply to the modified components.
In particular the glibc loader and libraries carry the GNU LGPL 2.1 or later
as specified in /usr/share/doc/libc6/copyright. You may modify and rebuild
them under the applicable licenses. The default policy requires prewarming
a changed library again. The injected binCFI runtime is 0BSD. The rewrite
tools and this project's scripts are BSD 2-Clause.

Read /usr/share/doc/nginx/copyright and /usr/share/doc/PACKAGE/copyright for
the installed packages, and /usr/share/common-licenses for the license texts.
The three adjacent LICENSE files cover the tooling, runtime and upstream
Docker scripts. The components are provided without warranty as described
in their respective licenses.

[Download the corresponding source, notices and rebuild instructions](https://github.com/bincfi/bincfi-images/releases/tag/nginx-1.30.9-sources-bincfi0.5.0-r1).
The linked bundle applies to the pinned release only. Experimental builds
with different versions require their own review and source materials.
