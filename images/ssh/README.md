# OpenSSH 10.0p1

Unofficial modified build by the binCFI project. Not affiliated with,
endorsed or supported by the upstream project.

```sh
docker pull ghcr.io/bincfi/ssh
```

For the [Compose example](compose.yaml), set `IMAGE=ghcr.io/bincfi/ssh`
to use the published Linux amd64 build. See the [catalog](../../README.md)
for version and digest pinning.

Debian reference image. Uses the package and startup files in [base](base/Dockerfile).
The Linux amd64 build uses prewarm + deny. It protects `/usr/sbin/sshd`
through `/usr/local/bin/bci-entry`. Keep the supplied startup path. Initialization
scripts and other commands remain outside the protected server.

The launcher creates host keys on first start. The tests check the OpenSSH banner and restart in default and verbose modes. No user or authorized keys are provisioned. Password and root login are disabled by default. Only the listening daemon is verified. Authentication, session helpers and login shells have no coverage claim.

Build and compare on a disposable Docker host from the repository root.

```sh
./bci build ssh
./bci verify ssh
IMAGE=bci-local/ssh:0.5.0 docker compose -f images/ssh/compose.yaml up
```

The [Compose example](compose.yaml) publishes no host ports.
See the [compatibility contract](../../docs/compatibility.md),
[prewarm list](prewarm.txt) and [source guide](distribution/README.md).
