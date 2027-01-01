# SPDX-License-Identifier: BSD-2-Clause
ARG BASE
FROM ${BASE}
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends python3-fastapi=0.115.11-4 uvicorn=0.32.0-3 python3-uvicorn python3-orjson && rm -rf /var/lib/apt/lists/*
ENV PYAPP_VERSION=0.115.11
COPY entry /usr/local/bin/bci-entry
COPY api.py /srv/api.py
USER 65534:65534
EXPOSE 8000
ENTRYPOINT ["/usr/local/bin/bci-entry"]
CMD ["/usr/bin/python3.13", "-m", "uvicorn", "api:app", "--app-dir", "/srv", "--host", "0.0.0.0", "--port", "8000"]
