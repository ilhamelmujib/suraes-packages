# s3

<p>
  <a href="CHANGELOG.md"><img alt="version 0.2.4" src="https://img.shields.io/badge/s3-v0.2.4-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <img alt="C libraries" src="https://img.shields.io/badge/C%20libraries-none-0e1512?style=flat-square">
  <img alt="TLS" src="https://img.shields.io/badge/TLS-1.3%20%C2%B7%201.2-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**An S3 client for AWS S3, MinIO, Cloudflare R2, Backblaze B2, Ceph and every server that
speaks the S3 protocol.** Pure Suraes over `std.net` and `std.tls`: no libcurl, no
OpenSSL, no AWS SDK. Objects, buckets, listings, multipart uploads with parallel parts,
presigned URLs, conditional requests, retries and a pool of keep-alive connections.

## Install

```sh
suraes add s3                  # or s3@0.2.4
```

s3 0.2 needs Suraes 0.4. With Suraes 0.3, use s3 0.1.0:
`suraes add s3 --git https://github.com/ilhamelmujib/suraes-packages.git --tag s3-v0.1.0 --dir s3`.

## Quick start

```suraes
import pkg.s3

fun main() -> Result[(), Error] {
    // AWS: s3.fromEnv() reads AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY, AWS_REGION, ~/.aws/…
    let c = s3.connect(endpoint="http://127.0.0.1:9000", accessKey="minio", secretKey="minio123")?
    c.createBucket("photos")?
    c.putText("photos", "hello.txt", "hello", metadata=["from": "suraes"])?
    print(c.getText("photos", "hello.txt")?)                 // hello
    c.putFile("photos", "videos/trip.mp4", "trip.mp4")?      // large files go in parallel parts
    for o in (c.listObjects("photos", prefix="videos/")?).objects {
        print("{o.key} {o.size}")
    }
    print(c.presignGet("photos", "hello.txt", expires=600)?) // a link that works for ten minutes
    ok(())
}
```

## Benchmarks

Eight workloads, the same in Suraes and in the official or most used S3 clients of Go
(aws-sdk-go-v2 and minio-go) and Rust (aws-sdk-s3), against one MinIO on the same machine
(Apple M5, macOS, loopback, best of 7 runs, each client in a process of its own, 16 MiB
parts with 8 at a time). Higher is better, except the start. [bench/](bench/) has the
programs, the settings and how to run them; [bench/RESULTS.md](bench/RESULTS.md) the raw
tables.

| Workload | Suraes | aws-sdk-go-v2 | minio-go | aws-sdk-s3 (Rust) |
|---|---:|---:|---:|---:|
| start: process start to first PUT+GET (ms, lower is better) | **1.3** | 1.5 | 1.5 | 1.7 |
| PUT 4 KB, 1 task (ops/s) | **1,692** | 1,612 | 1,613 | 1,475 |
| GET 4 KB, 1 task (ops/s) | **8,032** | 6,426 | 7,185 | 6,457 |
| PUT 4 KB, 32 tasks (ops/s) | **1,895** | 1,885 | 1,851 | 1,453 |
| GET 4 KB, 32 tasks (ops/s) | **32,897** | 15,657 | 13,306 | 18,866 |
| upload 100 MB file, multipart (MB/s) | **2,261** | 1,615 | 1,473 | 2,150 |
| download 100 MB to a file (MB/s) | 2,499 | 2,467 | 1,407 | **5,494** |
| list 2,000 keys (keys/s) | **58,387** | 50,636 | 44,984 | 58,010 |

CPU time per operation (milliseconds of user+sys, lower is better) and memory:

| Workload | Suraes | aws-sdk-go-v2 | minio-go | aws-sdk-s3 (Rust) |
|---|---:|---:|---:|---:|
| PUT 4 KB, 1 task | **0.020** | 0.080 | 0.080 | 0.045 |
| GET 4 KB, 1 task | **0.020** | 0.080 | 0.075 | 0.050 |
| PUT 4 KB, 32 tasks | **0.044** | 0.181 | 0.143 | 0.099 |
| GET 4 KB, 32 tasks | **0.036** | 0.216 | 0.177 | 0.132 |
| upload 100 MB file, multipart (ms per run) | **20** | 100 | 120 | 70 |
| download 100 MB to a file (ms per run) | **30** | 110 | 80 | 80 |
| list 2,000 keys | 0.001 | 0.004 | 0.006 | **0.000** |
| peak memory, MB (smallest / largest workload) | 2 / 30 | 15 / 25 | 14 / 27 | 16 / 212 |

**Downloading a large object to a file** has the Rust SDK ahead in this table, but its program
stopped the clock before its last write was done and its file closed, which the others wait for.
With that put right (2026-12-29, medians of 40 alternating runs against a small S3 server in
memory, on a busy machine) the same 100 MB take 21.7 ms here in 6 MB of memory and 27.0 ms in
the Rust SDK in 202 MB: this package writes the parts as they arrive, the Rust program keeps each
in memory until it is whole.

The `PUT` rows are limited by MinIO syncing each object to
disk, so every client is within a few percent of the others and the differences are noise
(the order changed between runs); the CPU rows show what each client spends to get there.
`GET`, start-up, CPU and memory were ahead of the others in every run we made; the 100 MB
upload and the listing are level with the Rust SDK (ahead in some runs, a few percent
behind in others) and ahead of the Go clients. The other clients were given the settings that help
them most (a larger idle-connection pool, no extra checksums, the same parts and
concurrency); the Suraes client sends `UNSIGNED-PAYLOAD`, as every client does over TLS.

Not measured: boto3 (not installed on the test machine), AWS S3 itself (the numbers come from
a local MinIO, so they say how much each client costs, not how fast a network is), and TLS
(the TLS handshake and record layer are `std.tls`'s, not this package's).

### Why it is fast

- A request is signed and written as one buffer: the canonical request and the signature
  are built from bytes, the signing key is kept for the day, and the body goes out with the
  head in one write when it is small, or straight from the file in pieces.
- A response head is parsed in place; a body is read straight into its own list (or into
  the file) with no copy per read; a listing is read by a scanner that makes no tree, one
  `ObjectInfo` per key.
- Connections are kept: a request takes an idle one with an atomic flag, not a lock, and tasks
  share the client without waiting for each other. A connection the server closed while idle
  is found and replaced without an error.
- Multipart parts are sent by tasks, each reading its own piece of the file; `getToFile` asks
  for ranges in parallel.


## What it does

| | |
|---|---|
| Connect | `s3.connect(endpoint=, region=, accessKey=, secretKey=, sessionToken=, pathStyle=, timeout=, maxRetries=, maxIdle=, signPayload=, tlsRoots=, tlsInsecure=, partSize=, multipartThreshold=, concurrency=)`; `s3.fromEnv(…)`; `s3.loadCredentials(profile)`; `client.stats()` `client.close()` |
| Write | `putObject(bucket, key, bytes, contentType=, metadata=, ifMatch=, ifNoneMatch=, cacheControl=, storageClass=, acl=, headers=)` `putText` `putFile` (multipart when large) |
| Read | `getObject` (with `start=`/`end=` ranges and `ifMatch=`/`ifNoneMatch=`/`ifModifiedSince=`/`ifUnmodifiedSince=`/`versionId=`) `getBytes` `getText` `getToFile` (parallel ranges) `headObject` `objectExists` |
| Delete, copy | `deleteObject` `deleteObjects` (1,000 a request) `copyObject` (server side, replaces metadata on request, parts above 5 GiB) |
| List | `listObjectsV2(prefix=, delimiter=, maxKeys=, token=, startAfter=)` → `ListPage`; `listObjects` (all pages); `forEachObject` |
| Buckets | `createBucket(bucket, region=)` `deleteBucket` `bucketExists` `listBuckets` |
| Multipart | automatic in `putObject`/`putFile`; by hand: `createMultipartUpload` `uploadPart` `completeMultipartUpload` `abortMultipartUpload` `listParts` `listMultipartUploads` |
| Presigned URLs | `presignGet` `presignPut` `presign(method, …)` for `GET` `PUT` `HEAD` `DELETE`, up to 7 days |
| Errors | `S3Error`: `.connect` `.io` `.protocol` `.api(ApiError)` `.invalid` `.file`; `e.status()` `e.code()` `e.isNotFound()` |

## Guides

### Servers and credentials

```suraes
let aws = s3.fromEnv()?                                              // the AWS tools' environment and profiles
let minio = s3.connect(endpoint="http://localhost:9000", accessKey="…", secretKey="…")?
let r2 = s3.connect(endpoint="https://<account>.r2.cloudflarestorage.com", region="auto",
    accessKey="…", secretKey="…")?
let tmp = s3.connect(accessKey=ak, secretKey=sk, sessionToken=token, region="eu-west-1")?
```

- `endpoint` empty means AWS S3 in `region`. A bucket is reached as `bucket.host/key` (virtual
  host) on AWS and as `host/bucket/key` (path style) elsewhere; `pathStyle=true|false` forces
  one. A bucket with dots in its name falls back to path style over TLS.
- `fromEnv` reads `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_SESSION_TOKEN`,
  `AWS_REGION` / `AWS_DEFAULT_REGION`, `AWS_ENDPOINT_URL_S3` / `AWS_ENDPOINT_URL`, and,
  without keys, the profile named by `AWS_PROFILE` (or `default`) in `~/.aws/credentials`
  and `~/.aws/config`. Arguments win over the environment.
- No connection is made until the first request. HTTPS checks the server's certificate
  against the system's roots or `tlsRoots`; `tlsInsecure=true` skips the check for a test
  server.
- A request goes out with `x-amz-content-sha256: UNSIGNED-PAYLOAD`, which every S3 server
  accepts; `signPayload=true` signs the SHA-256 of the body instead (slower).

### Many tasks, one client

A `Client` is shared by tasks: each request takes an idle connection (opening one when
none is free) and gives it back.

```suraes
scope {
    for key in keys {
        spawn {
            let _ = c.putText("logs", key, "…")
        }
    }
}
print(c.stats())          // idle connections, opened, requests, retries
```

A connection the server closed while idle is replaced and the request sent again at once.
Connection errors, 5xx answers, 429 and the throttling codes (`SlowDown`, …) are retried
`maxRetries` times with a growing, jittered wait; other errors come back at once.

### Large objects

`putFile` and `putObject` send a body longer than `multipartThreshold` (32 MiB) as a
multipart upload: `partSize` (16 MiB, raised so that there are at most 10,000 parts)
parts, `concurrency` (8) at a time, each retried by itself; if one fails for good the
upload is aborted. A file is read in pieces, so memory stays low. `getToFile` reads a
large object as parallel ranges, each tied to the first entity tag (`If-Match`), into a
file it writes as the bytes arrive.

### Conditions

```suraes
c.putText("b", "lock", "me", ifNoneMatch="*")?             // only if the key is free (412 otherwise)
c.putText("b", "doc", text, ifMatch=etag)?                 // only if nobody changed it
c.getObject("b", "doc", ifNoneMatch=etag)           // err with status 304 when it is still the same
```

A refused condition is `err(.api(…))` with `e.status()` 412 or 304. `examples/conditional.sur` is a
counter several programs can bump safely.

### Presigned URLs

`c.presignGet("b", "k", expires=3600)` and `presignPut` make links that work without
credentials until they expire. `query=["response-content-disposition": "attachment"]`
adds signed parameters.

### Errors

`S3Error.api` carries the server's `status`, `code` (`NoSuchKey`, `AccessDenied`,
`SlowDown`, …), `message`, `requestId` and, when the bucket lives in another region, its
`bucketRegion`: the client then signs for that region and sends the request again. A
`HEAD` has no body, so its code is made from the status (`NotFound`). `deleteObject` of a
missing key succeeds, as in S3.

## Not supported

S3 Select, object lock and legal hold, bucket policy, lifecycle, versioning and other
bucket configuration calls, server-side encryption with customer keys, event streams, and `aws-chunked` signed
streaming uploads. Object keys with control characters that XML cannot hold are not
read from listings (`encoding-type=url` is not used). A file for `putFile` must be writable (Suraes 0.3's `std.file` cannot open one read-only). Credentials from EC2/ECS/IRSA
metadata services and `aws sso` are not read: use `fromEnv` with keys or a session token.

## Tests

```sh
suraes test                                              # SigV4 vectors, XML, a fake server
S3_ENDPOINT=http://127.0.0.1:9000 S3_ACCESS_KEY=… S3_SECRET_KEY=… suraes test    # and a real server
```

The live tests make a bucket of their own for each test and remove it; without
`S3_ENDPOINT`, or when nothing answers there, they pass without doing anything. They were
run against MinIO.

## Trademarks

This is an independent client for [Amazon S3](https://aws.amazon.com/s3/), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by Amazon. Amazon Web Services, AWS and Amazon S3 are trademarks of Amazon.com, Inc. or its affiliates.
