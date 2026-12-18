# Benchmarks

The same workloads in six clients, each in its library's fastest usual way (prepared
statements, `LOAD DATA LOCAL INFILE`): suraes (`suraes/`, `suraes-pool/`), C (`c/`,
libmysqlclient on macOS, MariaDB Connector/C on Linux), Rust (`rust/`, the `mysql` crate),
Go (`go/`, `go-pool/`, go-sql-driver), JavaScript (`node/`, mysql2) and Python
(`python/`, mysqlclient). `setup.sql` makes the tables; `compare.py` runs the programs in
turns and prints the median over the rounds of each one's best of 5.

Each client reads the values the same way: in `rows` and `rows-named` the text column goes into a buffer
without a new string when the library has a way to (suraes `copyBytesAt`, C's bound buffer,
Go `sql.RawBytes`, Rust `row.as_ref`); JavaScript and Python have no such way and make a
string.

- Linux, in Docker, with the server in a container of its own: `sh linux/run.sh [mysql:8.0] [rounds]`
- macOS, against a server you run: `sh run-macos.sh [rounds]` (see the header of the script)

Results: [RESULTS.md](RESULTS.md).
