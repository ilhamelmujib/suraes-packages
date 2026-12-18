// The workloads of bench/README.md with aws-sdk-go-v2 and minio-go:
//
//	gobench aws|minio <workload>
package main

import (
	"bytes"
	"context"
	"fmt"
	"io"
	"net/http"
	"os"
	"strconv"
	"sync"
	"sync/atomic"
	"time"

	"github.com/aws/aws-sdk-go-v2/aws"
	awshttp "github.com/aws/aws-sdk-go-v2/aws/transport/http"
	"github.com/aws/aws-sdk-go-v2/credentials"
	"github.com/aws/aws-sdk-go-v2/feature/s3/manager"
	"github.com/aws/aws-sdk-go-v2/service/s3"
	"github.com/minio/minio-go/v7"
	mcreds "github.com/minio/minio-go/v7/pkg/credentials"
)

const bucket = "bench"

// conc is how many parts go at once (BENCH_CONC), the same for every client.
var conc = func() int {
	if n, err := strconv.Atoi(os.Getenv("BENCH_CONC")); err == nil && n > 0 {
		return n
	}
	return 8
}()

var ctx = context.Background()

func env(k, d string) string {
	if v := os.Getenv(k); v != "" {
		return v
	}
	return d
}

func emit(name string, ops int, d time.Duration) {
	fmt.Printf("%s\t%d\t%.6f\n", name, ops, d.Seconds())
}

func must(err error) {
	if err != nil {
		fmt.Fprintln(os.Stderr, "error:", err)
		os.Exit(1)
	}
}

// ops is what a workload needs of a client.
type ops interface {
	put(key string, body []byte) error
	get(key string) error
	putFile(key, path string) error
	getFile(key, path string) error
	list(prefix string) (int, error)
	ensureBucket() error
}

// ---------- aws-sdk-go-v2 ----------

type awsOps struct {
	c   *s3.Client
	up  *manager.Uploader
	dn  *manager.Downloader
}

func newAWS() *awsOps {
	endpoint := env("S3_ENDPOINT", "http://127.0.0.1:19000")
	hc := awshttp.NewBuildableClient().WithTransportOptions(func(t *http.Transport) {
		t.MaxIdleConnsPerHost = 64
		t.MaxIdleConns = 128
	})
	c := s3.New(s3.Options{
		Region:                     "us-east-1",
		BaseEndpoint:               aws.String(endpoint),
		UsePathStyle:               true,
		Credentials:                credentials.NewStaticCredentialsProvider(env("S3_ACCESS_KEY", ""), env("S3_SECRET_KEY", ""), ""),
		HTTPClient:                 hc,
		RequestChecksumCalculation: aws.RequestChecksumCalculationWhenRequired,
		ResponseChecksumValidation: aws.ResponseChecksumValidationWhenRequired,
	})
	return &awsOps{
		c:  c,
		up: manager.NewUploader(c, func(u *manager.Uploader) { u.PartSize = 16 << 20; u.Concurrency = conc }),
		dn: manager.NewDownloader(c, func(d *manager.Downloader) { d.PartSize = 16 << 20; d.Concurrency = conc }),
	}
}

func (a *awsOps) put(key string, body []byte) error {
	_, err := a.c.PutObject(ctx, &s3.PutObjectInput{Bucket: aws.String(bucket), Key: aws.String(key), Body: bytes.NewReader(body)})
	return err
}

func (a *awsOps) get(key string) error {
	r, err := a.c.GetObject(ctx, &s3.GetObjectInput{Bucket: aws.String(bucket), Key: aws.String(key)})
	if err != nil {
		return err
	}
	_, err = io.ReadAll(r.Body)
	r.Body.Close()
	return err
}

func (a *awsOps) putFile(key, path string) error {
	f, err := os.Open(path)
	if err != nil {
		return err
	}
	defer f.Close()
	_, err = a.up.Upload(ctx, &s3.PutObjectInput{Bucket: aws.String(bucket), Key: aws.String(key), Body: f})
	return err
}

func (a *awsOps) getFile(key, path string) error {
	f, err := os.Create(path)
	if err != nil {
		return err
	}
	defer f.Close()
	_, err = a.dn.Download(ctx, f, &s3.GetObjectInput{Bucket: aws.String(bucket), Key: aws.String(key)})
	return err
}

func (a *awsOps) list(prefix string) (int, error) {
	n := 0
	p := s3.NewListObjectsV2Paginator(a.c, &s3.ListObjectsV2Input{Bucket: aws.String(bucket), Prefix: aws.String(prefix)})
	for p.HasMorePages() {
		page, err := p.NextPage(ctx)
		if err != nil {
			return n, err
		}
		for _, o := range page.Contents {
			_ = *o.Key
			n++
		}
	}
	return n, nil
}

func (a *awsOps) ensureBucket() error { return nil }

// ---------- minio-go ----------

type minioOps struct{ c *minio.Client }

func newMinio() *minioOps {
	endpoint := env("S3_ENDPOINT", "http://127.0.0.1:19000")
	host := endpoint
	secure := false
	if len(host) > 8 && host[:8] == "https://" {
		host, secure = host[8:], true
	} else if len(host) > 7 && host[:7] == "http://" {
		host = host[7:]
	}
	tr, _ := minio.DefaultTransport(secure)
	tr.MaxIdleConnsPerHost = 64
	tr.MaxIdleConns = 128
	c, err := minio.New(host, &minio.Options{
		Creds:     mcreds.NewStaticV4(env("S3_ACCESS_KEY", ""), env("S3_SECRET_KEY", ""), ""),
		Secure:    secure,
		Transport: tr,
	})
	must(err)
	return &minioOps{c}
}

func (m *minioOps) put(key string, body []byte) error {
	_, err := m.c.PutObject(ctx, bucket, key, bytes.NewReader(body), int64(len(body)), minio.PutObjectOptions{})
	return err
}

func (m *minioOps) get(key string) error {
	o, err := m.c.GetObject(ctx, bucket, key, minio.GetObjectOptions{})
	if err != nil {
		return err
	}
	_, err = io.ReadAll(o)
	o.Close()
	return err
}

func (m *minioOps) putFile(key, path string) error {
	_, err := m.c.FPutObject(ctx, bucket, key, path, minio.PutObjectOptions{NumThreads: uint(conc), PartSize: 16 << 20})
	return err
}

func (m *minioOps) getFile(key, path string) error {
	return m.c.FGetObject(ctx, bucket, key, path, minio.GetObjectOptions{})
}

func (m *minioOps) list(prefix string) (int, error) {
	n := 0
	for o := range m.c.ListObjects(ctx, bucket, minio.ListObjectsOptions{Prefix: prefix, Recursive: true}) {
		if o.Err != nil {
			return n, o.Err
		}
		n++
	}
	return n, nil
}

func (m *minioOps) ensureBucket() error { return nil }

// ---------- the workloads ----------

func run(o ops, kind string, tasks, each int) {
	body := bytes.Repeat([]byte("a"), 4096)
	var failed int64
	var wg sync.WaitGroup
	t0 := time.Now()
	for t := 0; t < tasks; t++ {
		wg.Add(1)
		go func(t int) {
			defer wg.Done()
			for i := 0; i < each; i++ {
				key := fmt.Sprintf("s/%d", (t*each+i)%100)
				var err error
				if kind == "put" {
					err = o.put(key, body)
				} else {
					err = o.get(key)
				}
				if err != nil {
					atomic.AddInt64(&failed, 1)
				}
			}
		}(t)
	}
	wg.Wait()
	d := time.Since(t0)
	if failed > 0 {
		fmt.Fprintln(os.Stderr, failed, "operations failed")
		os.Exit(1)
	}
	emit(fmt.Sprintf("%s%d", kind, tasks), tasks*each, d)
}

func main() {
	if len(os.Args) < 3 {
		fmt.Fprintln(os.Stderr, "usage: gobench aws|minio <workload>")
		os.Exit(2)
	}
	var o ops
	switch os.Args[1] {
	case "aws":
		o = newAWS()
	case "minio":
		o = newMinio()
	default:
		os.Exit(2)
	}
	switch os.Args[2] {
	case "startup":
		t0 := time.Now()
		must(o.put("s/0", bytes.Repeat([]byte("a"), 4096)))
		must(o.get("s/0"))
		emit("startup", 2, time.Since(t0))
	case "put1":
		run(o, "put", 1, 2000)
	case "get1":
		run(o, "get", 1, 2000)
	case "put32":
		run(o, "put", 32, 250)
	case "get32":
		run(o, "get", 32, 250)
	case "upload":
		t0 := time.Now()
		must(o.putFile("up-"+os.Args[1], env("BENCH_FILE", "big.bin")))
		emit("upload", 1, time.Since(t0))
	case "download":
		out := env("BENCH_OUT", ".") + "/down-" + os.Args[1] + ".bin"
		t0 := time.Now()
		must(o.getFile("big", out))
		emit("download", 1, time.Since(t0))
		os.Remove(out)
	case "list":
		t0 := time.Now()
		n := 0
		for i := 0; i < 10; i++ {
			c, err := o.list("l/")
			must(err)
			n += c
		}
		emit("list", n, time.Since(t0))
	default:
		fmt.Fprintln(os.Stderr, "unknown workload")
		os.Exit(2)
	}
}
