// The pool workloads with pgxpool (Go): 16 goroutines share 8 connections. Best of 5
// runs, in milliseconds.
//
//	PG_URL=postgres://user:pass@127.0.0.1:5432/db go run .
package main

import (
	"context"
	"fmt"
	"math"
	"os"
	"sync"
	"time"

	"github.com/jackc/pgx/v5"
	"github.com/jackc/pgx/v5/pgxpool"
)

type item struct {
	ID   int32
	Name string
}

func best(name string, body func() error) {
	fastest := math.MaxFloat64
	for k := 0; k < 5; k++ {
		t := time.Now()
		if err := body(); err != nil {
			fmt.Fprintln(os.Stderr, name, err)
			os.Exit(1)
		}
		fastest = math.Min(fastest, time.Since(t).Seconds())
	}
	fmt.Printf("%s %.1f\n", name, fastest*1000)
}

func parallel(n int, body func(t int) error) error {
	var wg sync.WaitGroup
	errs := make(chan error, n)
	for t := 0; t < n; t++ {
		wg.Add(1)
		go func(t int) {
			defer wg.Done()
			if err := body(t); err != nil {
				errs <- err
			}
		}(t)
	}
	wg.Wait()
	close(errs)
	return <-errs
}

func main() {
	ctx := context.Background()
	cfg, err := pgxpool.ParseConfig(os.Getenv("PG_URL"))
	if err != nil {
		panic(err)
	}
	cfg.MaxConns = 8
	cfg.MinConns = 8
	db, err := pgxpool.NewWithConfig(ctx, cfg)
	if err != nil {
		panic(err)
	}
	parallel(8, func(int) error { _, err := db.Exec(ctx, "select pg_sleep(0.01)"); return err })

	best("pool-point", func() error {
		return parallel(16, func(t int) error {
			for k := 0; k < 2000; k++ {
				i := t*2000 + k
				var n int
				if err := db.QueryRow(ctx, "select $1::int + 1 as n", i).Scan(&n); err != nil {
					return err
				}
				if n != i+1 {
					return fmt.Errorf("wrong answer")
				}
			}
			return nil
		})
	})

	best("pool-rows", func() error {
		return parallel(16, func(int) error {
			for k := 0; k < 200; k++ {
				rows, _ := db.Query(ctx, "select i as id, 'item ' || i as name from generate_series(1, 100) i")
				all, err := pgx.CollectRows(rows, pgx.RowToStructByPos[item])
				if err != nil {
					return err
				}
				if len(all) != 100 {
					return fmt.Errorf("wrong count")
				}
			}
			return nil
		})
	})
}
