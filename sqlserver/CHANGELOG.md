# Changelog

## 0.1.0

The first version, for SQL Server 2022.

- `query`, `queryAs`, `queryEach`, `queryRow`, `queryAll`, `execute`, `batch` (with `GO`), and parameters `@p1`, `@p2`, ….
- Every type of the server as text, number, boolean or bytes, and `varchar` in the code pages of its collations.
- `insertInto` and `insertRows`: bulk loads. The server turns the values into the types of the columns.
- `transaction`, with savepoints inside another one; `migrate` and its companions.
- `pool`: a connection is given to its next user as new, without a round trip.
- Time limits that stop the statement and keep the connection.
- TLS with the certificate checked, as the default.
