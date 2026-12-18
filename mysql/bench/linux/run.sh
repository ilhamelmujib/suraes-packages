#!/bin/sh
# The benchmarks on Linux: a MySQL server in one container and the clients in another, on
# a network of their own. From bench/ (needs Docker, and suraes on the PATH):
#
#     sh linux/run.sh [image of the server, mysql:8.0] [rounds, 3]
#
# The server keeps its data in memory and does not flush its log to disk, so that the
# disk does not hide the clients' differences.
set -eu
cd "$(dirname "$0")/.."
SERVER_IMAGE=${1:-mysql:8.0}
export ROUNDS=${2:-3}
NET=surmy-net
SERVER=surmy-server
docker image inspect surmy-bench >/dev/null 2>&1 || docker build -t surmy-bench linux
docker network inspect $NET >/dev/null 2>&1 || docker network create $NET >/dev/null
docker rm -f $SERVER >/dev/null 2>&1 || true
docker run -d --name $SERVER --network $NET --tmpfs /var/lib/mysql -e MYSQL_ALLOW_EMPTY_PASSWORD=yes "$SERVER_IMAGE" \
  --skip-log-bin --innodb-flush-log-at-trx-commit=0 --innodb-doublewrite=0 --innodb-buffer-pool-size=512M \
  --local-infile=ON --max-connections=500 --max-allowed-packet=64M --skip-name-resolve >/dev/null
trap 'docker rm -f $SERVER >/dev/null 2>&1 || true' EXIT
i=0
until docker exec $SERVER mysql -uroot -h127.0.0.1 -e 'select 1' >/dev/null 2>&1; do
  i=$((i + 1)); [ $i -gt 120 ] && { echo "the server does not start"; exit 1; }
  sleep 1
done
docker exec $SERVER mysql -uroot -e "create database bench; create user 'bench'@'%'; grant all on *.* to 'bench'@'%'"
docker exec -i $SERVER mysql -uroot bench < setup.sql
# the suraes programs, for Linux, linked in the container
mkdir -p /tmp/lnx
(cd suraes && suraes build --target aarch64-linux --emit=obj -o /tmp/lnx/prog.o)
(cd suraes-pool && suraes build --target aarch64-linux --emit=obj -o /tmp/lnx/pool.o)
suraes runtime --target aarch64-linux -o /tmp/lnx/rt.o
docker volume create surmy-out >/dev/null
docker run --rm --network $NET -v "$PWD":/bench -v /tmp/lnx:/lnx -v surmy-out:/out -v surmy-go:/root/go \
  -e MYSQL_HOST=$SERVER -e MYSQL_PORT=3306 -e MYSQL_USER=bench -e MYSQL_DB=bench -e ROUNDS \
  -e WORKLOADS="${WORKLOADS:-}" surmy-bench sh /bench/linux/inner.sh
