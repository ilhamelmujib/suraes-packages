// The postgres package's workloads with pgx (Go): best of 5 runs, in milliseconds.
//
//	PG_URL=postgres://user:pass@127.0.0.1:5432/db go run .
package main

import (
	"context"
	"fmt"
	"math"
	"os"
	"time"

	"github.com/jackc/pgx/v5"
)

const rowsSQL = "select i as id, 'item ' || i as name, i * 1.5::float8 as price, i % 2 = 0 as ok from generate_series(1, 100000) i"
const insertSQL = "insert into bench_items values ($1, $2, $3, $4)"

type item struct {
	ID    int32   `db:"id"`
	Name  string  `db:"name"`
	Price float64 `db:"price"`
	OK    bool    `db:"ok"`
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

func main() {
	ctx := context.Background()
	db, err := pgx.Connect(ctx, os.Getenv("PG_URL"))
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
	defer db.Close(ctx)
	if _, err := db.Exec(ctx, "drop table if exists bench_items"); err != nil {
		panic(err)
	}
	if _, err := db.Exec(ctx, "create table bench_items (id int, name text, price float8, ok bool)"); err != nil {
		panic(err)
	}

	best("point", func() error {
		for i := 0; i < 20000; i++ {
			var n int32
			if err := db.QueryRow(ctx, "select $1::int + 1 as n", i).Scan(&n); err != nil {
				return err
			}
			if int(n) != i+1 {
				return fmt.Errorf("wrong answer")
			}
		}
		return nil
	})

	// rows as they arrive, by position
	best("rows", func() error {
		for k := 0; k < 10; k++ {
			rows, err := db.Query(ctx, rowsSQL)
			if err != nil {
				return err
			}
			sum := 0
			for rows.Next() {
				var it item
				if err := rows.Scan(&it.ID, &it.Name, &it.Price, &it.OK); err != nil {
					return err
				}
				sum += int(it.ID)
			}
			if rows.Err() != nil {
				return rows.Err()
			}
			if sum != 5000050000 {
				return fmt.Errorf("wrong sum")
			}
		}
		return nil
	})

	// all rows first, by position
	best("rows-all", func() error {
		for k := 0; k < 10; k++ {
			rows, _ := db.Query(ctx, rowsSQL)
			all, err := pgx.CollectRows(rows, pgx.RowToStructByPos[item])
			if err != nil {
				return err
			}
			sum := 0
			for _, it := range all {
				sum += int(it.ID)
			}
			if sum != 5000050000 {
				return fmt.Errorf("wrong sum")
			}
		}
		return nil
	})

	// all rows first, by column name
	best("rows-named", func() error {
		for k := 0; k < 10; k++ {
			rows, _ := db.Query(ctx, rowsSQL)
			all, err := pgx.CollectRows(rows, pgx.RowToStructByName[item])
			if err != nil {
				return err
			}
			sum := 0
			for _, it := range all {
				sum += int(it.ID)
			}
			if sum != 5000050000 {
				return fmt.Errorf("wrong sum")
			}
		}
		return nil
	})

	best("insert", func() error {
		if _, err := db.Exec(ctx, "truncate bench_items"); err != nil {
			return err
		}
		tx, err := db.Begin(ctx)
		if err != nil {
			return err
		}
		for i := 0; i < 10000; i++ {
			if _, err := tx.Exec(ctx, insertSQL, i, fmt.Sprintf("item %d", i), float64(i)*1.5, i%2 == 0); err != nil {
				return err
			}
		}
		return tx.Commit(ctx)
	})

	best("pipeline", func() error {
		if _, err := db.Exec(ctx, "truncate bench_items"); err != nil {
			return err
		}
		for b := 0; b < 10; b++ {
			batch := &pgx.Batch{}
			for j := 0; j < 1000; j++ {
				i := b*1000 + j
				batch.Queue(insertSQL, i, fmt.Sprintf("item %d", i), float64(i)*1.5, i%2 == 0)
			}
			br := db.SendBatch(ctx, batch)
			for j := 0; j < 1000; j++ {
				if _, err := br.Exec(); err != nil {
					return err
				}
			}
			if err := br.Close(); err != nil {
				return err
			}
		}
		return nil
	})

	best("copy", func() error {
		if _, err := db.Exec(ctx, "truncate bench_items"); err != nil {
			return err
		}
		i := 0
		n, err := db.CopyFrom(ctx, pgx.Identifier{"bench_items"}, []string{"id", "name", "price", "ok"},
			pgx.CopyFromFunc(func() ([]any, error) {
				if i == 200000 {
					return nil, nil
				}
				row := []any{int32(i), fmt.Sprintf("item %d", i), float64(i) * 1.5, i%2 == 0}
				i++
				return row, nil
			}))
		if err != nil {
			return err
		}
		if n != 200000 {
			return fmt.Errorf("copied %d", n)
		}
		return nil
	})
	if _, err := db.Exec(ctx, "drop table bench_items"); err != nil {
		panic(err)
	}
}
