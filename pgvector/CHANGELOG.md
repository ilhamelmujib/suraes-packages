# Changelog

## 0.1.1

- Runs on Suraes 0.7 too.
- A `vector` is written and read through NEON kernels of the compiler on arm64 (Suraes 0.7; older compilers and other processors run the same code as before): 1,536 numbers in
  about 1 µs each way, from about 3 µs.

## 0.1.0

First release. Needs Suraes 0.6, the `postgres` package and the pgvector extension.

- **Types**: `Vector`, `HalfVector`, `SparseVector` and `Bit`, each with its binary and text
  forms. Numbers are kept as `Double`s; the server keeps them as 32-bit floats (16-bit for
  `halfvec`), and a vector read back, in binary or text, holds those.
- **Binary both ways**: `v.value()` sends a parameter in pgvector's binary form; after
  `pgvector.register(pool)` (or `registerClient`) results and COPY are binary too. Results
  in text, before registering or on a statement's first run, are read as well.
- **Reading**: `vectorAt`, `vector`, `optionalVectorAt`, `halfVectorAt`, `sparseVectorAt`,
  `bitAt` on a `postgres.Row`.
- **Bulk loading**: `pgvector.write(w, v)` in `copyRows`.
- **Indexes and search**: `createIndex` / `indexSql` (HNSW, IVFFlat) for every distance and
  type, `Distance` with its operator and operator classes, and `tune` for `ef_search`,
  `probes` and iterative scans.
- **Hybrid search**: `fuse`, reciprocal rank fusion of id lists.
- **On the client**: L2, cosine, inner product and L1 distances, norms; Hamming and Jaccard
  distances and binary quantization of bit vectors.

It needed four additions to the `postgres` package: `Value.typed` (a parameter in the
binary form of any type), `readInBinary` on a client and a pool (an extension's types in
binary), `Row.rawAt` (a value's bytes without a copy), and `CopyWriter.binaryValue`.

Not in 0.1: arrays of vectors (`vector[]`), `@derive(Record)` fields of vector types (read
them with `vectorAt`), and the shortest text of a 32-bit float (text output writes the
`Double`, which reads back to the same float).
