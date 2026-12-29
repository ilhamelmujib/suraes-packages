# Changelog

## Unreleased

- Downloads to a file are written in pieces of 512 KB (4 MB before): a download of 100 MB takes 6 MB of memory.
- The fields that hold locks and atomics are `let`, so reading them takes no bookkeeping.

## 0.2.3

- Runs on Suraes 0.7 too.

## 0.2.2

- Works with Suraes 0.6 too (`suraes = ">=0.4, <0.7"`). No change in the code.

## 0.2.1

- Works with Suraes 0.5 too (`suraes = ">=0.4, <0.6"`). No change in the code.

## 0.2.0

Needs Suraes 0.4.

- The SigV4 URI encoding (`sigv4.encode`) and the base64 of `Content-MD5`/checksums (`sigv4.base64`) now come from `std.url` and `std.base64` (Suraes 0.4) instead of the package's own copies. Same output (upper-case hex, unreserved `A-Za-z0-9-._~`, `/` kept for object keys).

## 0.1.0

First release.

- **Client**: `s3.connect(endpoint, region, accessKey, secretKey, sessionToken, pathStyle, …)`
  for AWS S3, MinIO, Cloudflare R2, Backblaze B2, Ceph, Wasabi and other S3 servers;
  `s3.fromEnv()` reads `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_SESSION_TOKEN`,
  `AWS_REGION`, `AWS_ENDPOINT_URL_S3` and `~/.aws/credentials` / `~/.aws/config` profiles.
  Path style or virtual-host style (automatic: virtual host for AWS, path style elsewhere).
- **Signature Version 4**: headers, `UNSIGNED-PAYLOAD` (or the body's SHA-256 with
  `signPayload=true`), presigned `GET`/`PUT`/`HEAD`/`DELETE` URLs. Checked against the
  examples AWS publishes, with no server.
- **Objects**: `putObject`, `putText`, `putFile`, `getObject`, `getBytes`, `getText`,
  `getToFile`, `headObject`, `objectExists`, `deleteObject`, `deleteObjects`, `copyObject`
  (parts for a source over 5 GiB); content type, user metadata, `cacheControl`,
  `storageClass`, `acl`, any other header; conditional requests (`ifMatch`,
  `ifNoneMatch`, `ifModifiedSince`, `ifUnmodifiedSince`); byte ranges.
- **Listings**: `listObjectsV2` (prefix, delimiter, `maxKeys`, tokens, `startAfter`),
  `listObjects`, `forEachObject`.
- **Buckets**: `createBucket`, `deleteBucket`, `bucketExists`, `listBuckets`.
- **Multipart**: automatic for large bodies, with the parts sent in parallel by tasks and
  the upload aborted when one fails; `getToFile` reads large objects as parallel ranges;
  step by step with `createMultipartUpload`, `uploadPart`, `completeMultipartUpload`,
  `abortMultipartUpload`, `listParts`, `listMultipartUploads`.
- **Connections**: a pool of keep-alive connections inside the client, shared by tasks;
  HTTP and HTTPS (`std.tls`), chunked bodies; retries with backoff on connection errors,
  5xx and throttling; a connection the server closed while idle is replaced at once;
  the bucket's region is followed when the server names it.
- No C library, no libcurl, no OpenSSL.

Known limit: a file given to `putFile` is opened for writing as well (Suraes 0.3's
`std.file` has no read-only mode), so it must be writable.
