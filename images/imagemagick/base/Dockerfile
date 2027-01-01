# SPDX-License-Identifier: BSD-2-Clause
ARG BASE
FROM ${BASE}
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends imagemagick=8:7.1.1.43+dfsg1-1+deb13u16 && rm -rf /var/lib/apt/lists/*
ENV IMAGEMAGICK_VERSION=7.1.1.43
COPY entry /usr/local/bin/bci-entry
ENTRYPOINT ["/usr/local/bin/bci-entry"]
CMD ["-version"]
