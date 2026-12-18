# The clients of the benchmarks on Linux (Debian 12): C (MariaDB Connector/C), Rust, Go,
# Node.js and Python, to run beside a MySQL server in another container.
FROM golang:1-bookworm AS go
FROM node:22-bookworm-slim AS node
FROM rust:1-bookworm
RUN apt-get update && apt-get install -y --no-install-recommends libmariadb-dev libmariadb-dev-compat \
      python3 python3-dev python3-venv pkg-config build-essential default-mysql-client \
    && rm -rf /var/lib/apt/lists/*
COPY --from=go /usr/local/go /usr/local/go
COPY --from=node /usr/local/bin/node /usr/local/bin/node
COPY --from=node /usr/local/lib/node_modules /usr/local/lib/node_modules
RUN ln -s /usr/local/lib/node_modules/npm/bin/npm-cli.js /usr/local/bin/npm
ENV PATH=/usr/local/go/bin:/venv/bin:$PATH
RUN python3 -m venv /venv && /venv/bin/pip install --no-cache-dir mysqlclient
WORKDIR /bench
