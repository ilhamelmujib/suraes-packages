# Changelog

## 0.1.0

The first version.

- `put`, `create`, `get`, `delete`, `update` and `updated`, with your structs as items and conditions for each write.
- `query`, `scan`, `each`, `eachOfAll` and `count`, also over indexes, with pages whose place fits into a URL.
- `getMany` and `writer`: many items, with what the server left undone sent again.
- `transaction`: up to 100 writes, or none.
- Tables: `createTable`, `state`, `deleteTable`, `tables`, `expireBy`.
- Credentials from the program, the environment, `~/.aws`, ECS, EKS Pod Identity and EC2.
