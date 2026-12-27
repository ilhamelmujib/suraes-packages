# Changelog

## 0.1.0

The first version, for Elasticsearch 9 and OpenSearch 3.

- Documents: `put` (also only if nobody changed it), `add`, `create`, `change`, `get`, `has`, `delete`, `deleteWhere`.
- `search` into your structs, with sorting, highlighting and groups; `each` for everything there is; `count`.
- `writer`: many documents in few requests, with the ones that failed named.
- Queries in `pkg.elasticsearch.query`, groups (aggregations) in `pkg.elasticsearch.group`.
- Indexes and aliases: `createIndex`, `deleteIndex`, `point`; any other request with `request`.
