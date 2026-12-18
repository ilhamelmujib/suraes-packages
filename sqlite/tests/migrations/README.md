Migrations of `migrations_test.sur`: `001_items` creates a table, `002_price` adds a column,
`003_index` runs outside a transaction. Each has a `.down.sql` that undoes it.
