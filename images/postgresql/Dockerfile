# SPDX-License-Identifier: BSD-2-Clause
ARG TOOLKIT
ARG UPSTREAM
FROM ${TOOLKIT} AS tools
FROM ${UPSTREAM} AS base
FROM base AS prepare
USER 0
COPY --from=tools /opt/bincfi /opt/bincfi
COPY prepare.py prewarm.txt /tmp/
ARG ENTRY_SHA
RUN /opt/bincfi/bin/python3.12 -I /tmp/prepare.py /usr/lib/postgresql/17/bin/postgres /usr/local/bin/docker-entrypoint.sh "$ENTRY_SHA"

FROM base
COPY notices/ /usr/share/doc/bincfi-images/
COPY --from=prepare /tmp/protected-entry /usr/local/bin/docker-entrypoint.sh
COPY --from=prepare /lib64/ld-bincfi64.so.2 /lib64/ld-bincfi64.so.2
COPY --from=prepare /var/lib/bincfi /var/lib/bincfi
ENV BINCFI_STORE=/var/lib/bincfi BINCFI_UNINSTRUMENTED=deny BINCFI_LOG=stderr
