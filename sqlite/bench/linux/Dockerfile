# A Linux (Debian 12) to build suraes and to test the package: gcc, make, and libsqlite3-0
# (the library only: no libsqlite3-dev, no sqlite3.h, to show the package needs neither).
FROM debian:bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends build-essential libsqlite3-0 ca-certificates \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /work
