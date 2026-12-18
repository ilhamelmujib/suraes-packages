// The pool workloads with database/sql's pool (go-sql-driver/mysql): 16 goroutines share
// 8 connections. Best of 5 runs, in milliseconds.
package main

import (
	"database/sql"
	"fmt"
	"math"
	"os"
	"sync"
	"time"

	_ "github.com/go-sql-driver/mysql"
)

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
	env := func(k, d string) string {
		if v := os.Getenv(k); v != "" {
			return v
		}
		return d
	}
	dsn := fmt.Sprintf("%s:%s@tcp(%s:%s)/%s?tls=false", env("MYSQL_USER", "root"), env("MYSQL_PASSWORD", ""),
		env("MYSQL_HOST", "127.0.0.1"), env("MYSQL_PORT", "3306"), env("MYSQL_DB", "bench"))
	db, err := sql.Open("mysql", dsn)
	if err != nil {
		panic(err)
	}
	db.SetMaxOpenConns(8)
	db.SetMaxIdleConns(8)
	parallel(8, func(int) error { _, err := db.Exec("select sleep(0.01)"); return err })

	// prepared on the pool: each connection prepares it when it first runs it
	point, err := db.Prepare("select ? + 1 as n")
	if err != nil {
		panic(err)
	}
	rows, err := db.Prepare("select id, name from bench_rows where id <= 100")
	if err != nil {
		panic(err)
	}
	best("pool-point", func() error {
		return parallel(16, func(t int) error {
			for k := 0; k < 2000; k++ {
				i := t*2000 + k
				var n int
				if err := point.QueryRow(i).Scan(&n); err != nil {
					return err
				}
				if n != i+1 {
					return fmt.Errorf("wrong answer")
				}
			}
			return nil
		})
	})
	type item struct {
		id   int32
		name string
	}
	best("pool-rows", func() error {
		return parallel(16, func(int) error {
			for k := 0; k < 200; k++ {
				r, err := rows.Query()
				if err != nil {
					return err
				}
				items := make([]item, 0, 100)
				for r.Next() {
					var it item
					if err := r.Scan(&it.id, &it.name); err != nil {
						return err
					}
					items = append(items, it)
				}
				r.Close()
				if len(items) != 100 {
					return fmt.Errorf("wrong count")
				}
			}
			return nil
		})
	})
}
