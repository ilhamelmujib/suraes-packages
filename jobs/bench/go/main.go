// River (github.com/riverqueue/river) on the workloads of bench/README.md:
// `gobench <workload>`. Prints `name ops secs p50µs p99µs check`.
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
	"github.com/riverqueue/river"
	"github.com/riverqueue/river/riverdriver/riverpgxv5"
	"github.com/riverqueue/river/rivermigrate"
)

type NoopArgs struct {
	N int `json:"n"`
}

func (NoopArgs) Kind() string { return "noop" }

type NoopWorker struct {
	river.WorkerDefaults[NoopArgs]
	worked *atomic.Int64
	started chan time.Time
}

func (w *NoopWorker) Work(ctx context.Context, job *river.Job[NoopArgs]) error {
	if w.started != nil {
		w.started <- time.Now()
	}
	w.worked.Add(1)
	return nil
}

func emit(name string, ops int, secs float64, lat []float64, check int) {
	sort.Float64s(lat)
	p50, p99 := 0.0, 0.0
	if len(lat) > 0 {
		p50 = lat[len(lat)/2]
		i := len(lat) * 99 / 100
		if i >= len(lat) {
			i = len(lat) - 1
		}
		p99 = lat[i]
	}
	fmt.Printf("%s\t%d\t%.6f\t%.0f\t%.0f\t%d\n", name, ops, secs, math.Round(p50*1e6), math.Round(p99*1e6), check)
}

func must(err error) {
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}

func main() {
	what := os.Args[1]
	ctx := context.Background()
	cfg, err := pgxpool.ParseConfig(os.Getenv("PG_URL"))
	must(err)
	cfg.MaxConns = 120
	pool, err := pgxpool.NewWithConfig(ctx, cfg)
	must(err)
	defer pool.Close()
	driver := riverpgxv5.New(pool)
	m, err := rivermigrate.New(driver, nil)
	must(err)
	_, err = m.Migrate(ctx, rivermigrate.DirectionUp, nil)
	must(err)
	_, err = pool.Exec(ctx, "TRUNCATE river_job")
	must(err)

	var worked atomic.Int64
	w := &NoopWorker{worked: &worked}
	workers := river.NewWorkers()
	river.AddWorker(workers, w)
	newClient := func(run bool) *river.Client[pgx.Tx] {
		conf := &river.Config{
			FetchCooldown:     2 * time.Millisecond,
			FetchPollInterval: 20 * time.Millisecond,
			Workers:           workers,
		}
		if run {
			conf.Queues = map[string]river.QueueConfig{river.QueueDefault: {MaxWorkers: 100}}
		}
		c, err := river.NewClient(driver, conf)
		must(err)
		return c
	}
	insertOnly := newClient(false)

	switch what {
	case "insert1":
		lat := make([]float64, 0, 5000)
		t0 := time.Now()
		for i := 0; i < 5000; i++ {
			a := time.Now()
			_, err := insertOnly.Insert(ctx, NoopArgs{N: i}, nil)
			must(err)
			lat = append(lat, time.Since(a).Seconds())
		}
		emit("insert1", 5000, time.Since(t0).Seconds(), lat, count(ctx, pool))
	case "insert16":
		var mu sync.Mutex
		var lat []float64
		var wg sync.WaitGroup
		t0 := time.Now()
		for t := 0; t < 16; t++ {
			wg.Add(1)
			go func() {
				defer wg.Done()
				mine := make([]float64, 0, 1000)
				for i := 0; i < 1000; i++ {
					a := time.Now()
					_, err := insertOnly.Insert(ctx, NoopArgs{N: i}, nil)
					must(err)
					mine = append(mine, time.Since(a).Seconds())
				}
				mu.Lock()
				lat = append(lat, mine...)
				mu.Unlock()
			}()
		}
		wg.Wait()
		emit("insert16", 16000, time.Since(t0).Seconds(), lat, count(ctx, pool))
	case "insertMany":
		t0 := time.Now()
		for b := 0; b < 100; b++ {
			batch := make([]river.InsertManyParams, 1000)
			for i := range batch {
				batch[i] = river.InsertManyParams{Args: NoopArgs{N: b*1000 + i}}
			}
			_, err := insertOnly.InsertMany(ctx, batch)
			must(err)
		}
		emit("insertMany", 100000, time.Since(t0).Seconds(), nil, count(ctx, pool))
	case "work":
		for b := 0; b < 50; b++ {
			batch := make([]river.InsertManyParams, 1000)
			for i := range batch {
				batch[i] = river.InsertManyParams{Args: NoopArgs{N: b*1000 + i}}
			}
			_, err := insertOnly.InsertManyFast(ctx, batch)
			must(err)
		}
		c := newClient(true)
		t0 := time.Now()
		must(c.Start(ctx))
		for worked.Load() < 50000 {
			time.Sleep(time.Millisecond)
		}
		must(c.Stop(ctx))
		emit("work", 50000, time.Since(t0).Seconds(), nil, completed(ctx, pool))
	case "latency":
		w.started = make(chan time.Time, 1)
		c := newClient(true)
		must(c.Start(ctx))
		time.Sleep(500 * time.Millisecond)
		lat := make([]float64, 0, 300)
		t0 := time.Now()
		for i := 0; i < 300; i++ {
			a := time.Now()
			_, err := insertOnly.Insert(ctx, NoopArgs{N: i}, nil)
			must(err)
			s := <-w.started
			lat = append(lat, s.Sub(a).Seconds())
		}
		secs := time.Since(t0).Seconds()
		must(c.Stop(ctx))
		emit("latency", 300, secs, lat, completed(ctx, pool))
	case "mixed":
		c := newClient(true)
		must(c.Start(ctx))
		var wg sync.WaitGroup
		t0 := time.Now()
		for t := 0; t < 4; t++ {
			wg.Add(1)
			go func() {
				defer wg.Done()
				for i := 0; i < 10000; i++ {
					_, err := insertOnly.Insert(ctx, NoopArgs{N: i}, nil)
					must(err)
				}
			}()
		}
		wg.Wait()
		for worked.Load() < 40000 {
			time.Sleep(time.Millisecond)
		}
		must(c.Stop(ctx))
		emit("mixed", 40000, time.Since(t0).Seconds(), nil, completed(ctx, pool))
	default:
		must(fmt.Errorf("unknown workload %s", what))
	}
}

func count(ctx context.Context, pool *pgxpool.Pool) int {
	var n int
	must(pool.QueryRow(ctx, "SELECT count(*) FROM river_job").Scan(&n))
	return n
}

func completed(ctx context.Context, pool *pgxpool.Pool) int {
	var n int
	must(pool.QueryRow(ctx, "SELECT count(*) FROM river_job WHERE state = 'completed'").Scan(&n))
	return n
}
