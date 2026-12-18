# Results

Measured on a MacBook Air (Apple silicon, 10 cores), macOS, with MongoDB 7.0 in a Docker
Desktop container on the same machine (a replica set of one member, SCRAM login, the port
published to the host), Go 1.27 with `mongo-go-driver` v2.2.0, Rust 1.98 with the `mongodb`
crate 3.11 (release build, LTO) and suraes 0.3 with this package 0.1.0. Every program
was run 3 times for each workload (a process of its own each time; best of 5 runs inside);
the tables have the median. The server is shared by all, over the same Docker network
path, so the workloads that wait for it (the inserts and the single reads) differ by a few
per cent, which is about the noise of a run: read them as ties unless the difference is
more than 10%.

## Time (milliseconds, lower is better)

| workload | suraes | Go | Rust | suraes vs best |
|---|---:|---:|---:|---|
| startup | 19.4 | **4.5** | 5.4 | 0.23× SLOWER |
| startup_noauth | 3.0 | **1.6** | 2.5 | 0.52× SLOWER |
| insert_one_c1_2000 | **674.7** | 718.0 | 775.6 | 1.06× faster |
| insert_one_c32_6400 | **471.3** | 473.7 | 810.4 | 1.00× faster |
| insert_many_10k | **31.9** | 41.1 | 38.7 | 1.21× faster |
| find_one_by_id_c1_3000 | **378.8** | 426.3 | 509.2 | 1.13× faster |
| find_10k_struct | 34.4 | 19.9 | **9.4** | 0.27× SLOWER |
| find_10k_flat | **6.0** | 13.9 | 8.4 | 1.42× faster |
| find_10k_doc | **10.5** | 28.2 | 17.3 | 1.64× faster |
| bson_encode_100k | **19.4** | 55.5 | 23.7 | 1.22× faster |
| bson_decode_100k | **57.0** | 209.8 | 93.8 | 1.65× faster |
| bson_decode_struct_100k | 228.0 | 185.1 | **43.4** | 0.19× SLOWER |

## Where suraes loses

- **startup**: 15 ms of the 19 are the 15,000 rounds of PBKDF2 that SCRAM-SHA-256 asks for,
  which `std.crypto` does in suraes in 15 ms and Go and Rust do in 2–3 ms. A connection with no
  login takes about the same time in all three (`startup_noauth`). The salted password is
  kept, so the pool's other connections do not pay it again.
- **find_10k_struct** and **bson_decode_struct_100k**: a struct with a nested document
  and a list is read through `@derive(Json)`: the document is written as JSON text
  (0.8 µs) and `json.decode` reads it (2 µs). Serde in Rust reads the bytes straight into the
  struct (0.4 µs). A flat struct with `@derive(Record)` is read without JSON
  (`find_10k_flat`), and then suraes is the fastest.

## CPU and memory

CPU per operation (microseconds of user+system time, setup subtracted) and peak memory (MB):
| workload | suraes µs/op | Go µs/op | Rust µs/op |
|---|---:|---:|---:|
| insert_one_c1_2000 | 39.0 | 136.0 | 125.0 |
| insert_one_c32_6400 | 46.6 | 65.3 | 62.2 |
| insert_many_10k | 0.8 | 2.2 | 1.0 |
| find_one_by_id_c1_3000 | 18.7 | 50.0 | 70.7 |
| find_10k_struct | 3.2 | 2.8 | 0.8 |
| find_10k_flat | 0.2 | 1.6 | 0.6 |
| find_10k_doc | 0.8 | 4.2 | 1.4 |
| bson_encode_100k | 0.2 | 0.6 | 0.3 |
| bson_decode_100k | 0.6 | 2.6 | 0.9 |
| bson_decode_struct_100k | 2.3 | 2.4 | 0.4 |

| | suraes | Go | Rust |
|---|---:|---:|---:|
| peak memory, seeded 10k docs (MB) | 17 | 38 | 46 |
| peak memory, find 10k decoded (MB) | 41 | 41 | 52 |
| startup, whole process wall (ms) | 20 | 0 | 10 |


CPU per operation is the user and system time of the process, minus that of a process
that only loaded the data, over the operations done: it includes everything the
process does, the runtime's threads and the garbage collector of Go.

## Raw numbers

`results.txt`: client, workload, milliseconds of the workload, CPU milliseconds of the
process, peak memory in KB, wall milliseconds of the process; one line for each of the 3
rounds.
