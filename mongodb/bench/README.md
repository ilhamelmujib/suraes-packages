# Benchmarks

The same workloads in suraes (this package), Go (the official `mongo-go-driver` v2) and
Rust (the official `mongodb` crate 3.x, async on tokio), against one MongoDB server
(`MONGO_URL`). Each program prints one line per workload: its name and the best of 5
runs, in milliseconds. `run.sh` runs each workload in a process of its own, 3 times, and
takes the time of the process (user + system CPU), its peak memory and the startup from
`time(1)`. `report.py` makes the tables; [RESULTS.md](RESULTS.md) has the latest.

| Workload | What it does |
|---|---|
| startup | connect, log in (SCRAM-SHA-256) and ping |
| startup_noauth | the same on a connection with no login: what the connect costs without SCRAM |
| insert_one_c1_2000 | 2,000 `insertOne` of a document of 7 fields (a nested document and a list among them), one at a time |
| insert_one_c32_6400 | 32 tasks (goroutines, tokio tasks) each inserting 200 of them |
| insert_many_10k | one `insertMany` of 10,000 documents (built before the clock starts), then the collection is dropped |
| find_one_by_id_c1_3000 | 3,000 `findOne` by `_id` into a struct, one at a time |
| find_10k_struct | `find` of 10,000 documents into a struct with the 7 fields, the nested document and the list (suraes: `@derive(Record)`, `findAllRecords`) |
| find_10k_flat | the same into a struct of the 5 flat fields (suraes: `@derive(Record)`, `findAllRecords`) |
| find_10k_doc | the same into untyped documents (`bson.D`, `Document`, `[Doc]`) |
| bson_encode_100k | 100,000 encodings of the document to BSON bytes (no server) |
| bson_decode_100k | 100,000 decodings of the bytes into an untyped document |
| bson_decode_struct_100k | 100,000 decodings into the struct (suraes: BSON to JSON text to `json.decode`) |

Each client uses its default pool (100 connections), the same URL, a login, and a replica
set of one member. CPU per operation is the process's CPU time minus that of a process
that only loaded the data, divided by the operations done (5 runs).

## Running

```sh
# a server: a single-member replica set with a login
docker run -d --name mongo-bench -p 27017:27017 -e MONGO_INITDB_ROOT_USERNAME=root \
  -e MONGO_INITDB_ROOT_PASSWORD=pw --entrypoint bash mongo:7 -c 'openssl rand -base64 756 > /data/keyfile \
  && chmod 400 /data/keyfile && chown mongodb:mongodb /data/keyfile && exec docker-entrypoint.sh mongod \
  --replSet rs0 --keyFile /data/keyfile --bind_ip_all'
docker exec mongo-bench mongosh -u root -p pw --authenticationDatabase admin \
  --eval 'rs.initiate({_id:"rs0",members:[{_id:0,host:"localhost:27017"}]})'

export MONGO_URL='mongodb://root:pw@localhost:27017/?authSource=admin&replicaSet=rs0'
export MONGO_URL_NOAUTH='mongodb://localhost:27017/?replicaSet=rs0'
sh run.sh                      # builds the three programs and runs them: results.txt
python3 report.py results.txt  # the tables
```

Or one program by hand: `(cd suraes && suraes build && ONLY=find_10k_doc ./build/mongobench)`,
`(cd go && go run .)`, `(cd rust && cargo run --release)`. `ONLY=name` runs one workload.

`run.sh` takes a lock (`BENCH_LOCK`, a folder made with `mkdir`) so that two benchmarks on
one machine do not overlap, and waits while it exists.
