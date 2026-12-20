// The workloads of bench/README.md with pgx v5 and pgvector-go (binary both ways).
// One workload per run: `gobench <workload>`; prints `name ops seconds p50(µs) p99(µs)
// check`, tab-separated.
package main

import (
	"context"
	"fmt"
	"math"
	"os"
	"sort"
	"sync"
	"sync/atomic"
	"time"

	"github.com/jackc/pgx/v5"
	"github.com/jackc/pgx/v5/pgxpool"
	"github.com/pgvector/pgvector-go"
	pgxvec "github.com/pgvector/pgvector-go/pgx"
)

// The same numbers in every client: a 64-bit LCG, the top 24 bits as a fraction - 0.5.
type gen struct{ x uint64 }

func (g *gen) next() float64 {
	g.x = g.x*6364136223846793005 + 1442695040888963407
	return float64((g.x>>40)&0xffffff)/16777216.0 - 0.5
}

func (g *gen) vector(dim int) pgvector.Vector {
	out := make([]float32, dim)
	for i := range out {
		out[i] = float32(g.next())
	}
	return pgvector.NewVector(out)
}

func quantile(xs []float64, q float64) float64 {
	if len(xs) == 0 {
		return 0
	}
	s := append([]float64(nil), xs...)
	sort.Float64s(s)
	return s[int(math.Round(float64(len(s)-1)*q))]
}

func report(name string, ops int, secs float64, lat []float64, check int64) {
	fmt.Printf("%s\t%d\t%.6f\t%.0f\t%.0f\t%d\n", name, ops, secs, math.Round(quantile(lat, 0.5)*1e6), math.Round(quantile(lat, 0.99)*1e6), check)
}

func must(err error) {
	if err != nil {
		panic(err)
	}
}

const insertSQL = "INSERT INTO bench_insert (embedding) VALUES ($1)"
const knnSQL = "SELECT id FROM bench_knn ORDER BY embedding <=> $1 LIMIT 10"

func connect(ctx context.Context, url string) *pgx.Conn {
	c, err := pgx.Connect(ctx, url)
	must(err)
	must(pgxvec.RegisterTypes(ctx, c))
	return c
}

func pool(ctx context.Context, url string) *pgxpool.Pool {
	cfg, err := pgxpool.ParseConfig(url)
	must(err)
	cfg.MaxConns = 16
	cfg.AfterConnect = func(ctx context.Context, c *pgx.Conn) error { return pgxvec.RegisterTypes(ctx, c) }
	p, err := pgxpool.NewWithConfig(ctx, cfg)
	must(err)
	return p
}

func main() {
	ctx := context.Background()
	url := os.Getenv("PG_URL")
	if url == "" {
		url = "postgres://postgres:vec@127.0.0.1:15500/vec"
	}
	w := os.Args[1]
	switch w {
	case "insert1":
		c := connect(ctx, url)
		_, err := c.Exec(ctx, "TRUNCATE bench_insert")
		must(err)
		g := gen{1}
		n := 5000
		lat := make([]float64, 0, n)
		t0 := time.Now()
		for i := 0; i < n; i++ {
			s := time.Now()
			_, err := c.Exec(ctx, insertSQL, g.vector(1536))
			must(err)
			lat = append(lat, time.Since(s).Seconds())
		}
		report(w, n, time.Since(t0).Seconds(), lat, int64(n))
	case "insert16":
		p := pool(ctx, url)
		_, err := p.Exec(ctx, "TRUNCATE bench_insert")
		must(err)
		each := 500
		var mu sync.Mutex
		var lats []float64
		var wg sync.WaitGroup
		t0 := time.Now()
		for k := 0; k < 16; k++ {
			wg.Add(1)
			go func(k int) {
				defer wg.Done()
				g := gen{uint64(k + 1)}
				mine := make([]float64, 0, each)
				for i := 0; i < each; i++ {
					s := time.Now()
					_, err := p.Exec(ctx, insertSQL, g.vector(1536))
					must(err)
					mine = append(mine, time.Since(s).Seconds())
				}
				mu.Lock()
				lats = append(lats, mine...)
				mu.Unlock()
			}(k)
		}
		wg.Wait()
		report(w, 16*each, time.Since(t0).Seconds(), lats, int64(16*each))
	case "copy":
		c := connect(ctx, url)
		_, err := c.Exec(ctx, "TRUNCATE bench_copy")
		must(err)
		g := gen{7}
		n := 50000
		i := 0
		t0 := time.Now()
		got, err := c.CopyFrom(ctx, pgx.Identifier{"bench_copy"}, []string{"id", "embedding"}, pgx.CopyFromFunc(func() ([]any, error) {
			if i == n {
				return nil, nil
			}
			row := []any{int64(i), g.vector(768)}
			i++
			return row, nil
		}))
		must(err)
		report(w, int(got), time.Since(t0).Seconds(), nil, got)
	case "read":
		c := connect(ctx, url)
		sql := "SELECT id, embedding FROM bench_read ORDER BY id"
		var check int64
		var n int
		var secs float64
		for round := 0; round < 2; round++ {
			check, n = 0, 0
			t0 := time.Now()
			rows, err := c.Query(ctx, sql)
			must(err)
			var id int64
			var v pgvector.Vector
			for rows.Next() {
				must(rows.Scan(&id, &v))
				s := v.Slice()
				check += int64(math.Round(float64(s[0])*1e6)) + int64(len(s))
				n++
			}
			must(rows.Err())
			secs = time.Since(t0).Seconds()
		}
		report(w, n, secs, nil, check)
	case "knn":
		c := connect(ctx, url)
		g := gen{99}
		_, err := c.Exec(ctx, knnSQL, g.vector(128))
		must(err)
		n := 2000
		lat := make([]float64, 0, n)
		var check int64
		t0 := time.Now()
		for i := 0; i < n; i++ {
			s := time.Now()
			rows, err := c.Query(ctx, knnSQL, g.vector(128))
			must(err)
			for rows.Next() {
				check++
			}
			must(rows.Err())
			lat = append(lat, time.Since(s).Seconds())
		}
		report(w, n, time.Since(t0).Seconds(), lat, check)
	case "knn16":
		p := pool(ctx, url)
		each := 250
		var mu sync.Mutex
		var lats []float64
		var total atomic.Int64
		var wg sync.WaitGroup
		t0 := time.Now()
		for k := 0; k < 16; k++ {
			wg.Add(1)
			go func(k int) {
				defer wg.Done()
				g := gen{uint64(1000 + k)}
				mine := make([]float64, 0, each)
				for i := 0; i < each; i++ {
					s := time.Now()
					rows, err := p.Query(ctx, knnSQL, g.vector(128))
					must(err)
					for rows.Next() {
						total.Add(1)
					}
					must(rows.Err())
					mine = append(mine, time.Since(s).Seconds())
				}
				mu.Lock()
				lats = append(lats, mine...)
				mu.Unlock()
			}(k)
		}
		wg.Wait()
		report(w, 16*each, time.Since(t0).Seconds(), lats, total.Load())
	case "encode":
		g := gen{3}
		v := g.vector(1536)
		n := 20000
		var check int64
		t0 := time.Now()
		for i := 0; i < n; i++ {
			b, err := v.EncodeBinary(nil)
			must(err)
			check += int64(len(b))
		}
		report(w, n, time.Since(t0).Seconds(), nil, check)
	case "decode":
		g := gen{3}
		b, _ := g.vector(1536).EncodeBinary(nil)
		n := 20000
		var check int64
		t0 := time.Now()
		for i := 0; i < n; i++ {
			var v pgvector.Vector
			must(v.DecodeBinary(b))
			check += int64(len(v.Slice()))
		}
		report(w, n, time.Since(t0).Seconds(), nil, check)
	default:
		panic("unknown workload " + w)
	}
}
