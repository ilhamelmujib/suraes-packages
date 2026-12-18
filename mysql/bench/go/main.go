// go-sql-driver/mysql on the workloads of bench/README.md: prepared statements through
// database/sql, one connection, and LOAD DATA LOCAL INFILE from a reader.
package main

import (
	"bytes"
	"database/sql"
	"fmt"
	"io"
	"os"
	"strconv"
	"time"

	"github.com/go-sql-driver/mysql"
)

func must(err error) {
	if err != nil {
		fmt.Fprintln(os.Stderr, "error:", err)
		os.Exit(1)
	}
}

type item struct {
	id    int32
	name  string
	price float64
	ok    bool
}

// feed makes the rows of the load as the driver reads them.
type feed struct {
	next int
	buf  bytes.Buffer
}

func (f *feed) Read(p []byte) (int, error) {
	for f.buf.Len() < len(p) && f.next < 200000 {
		i := f.next
		f.next++
		okv := 0
		if i%2 == 0 {
			okv = 1
		}
		f.buf.WriteString(strconv.Itoa(i))
		f.buf.WriteString("\titem ")
		f.buf.WriteString(strconv.Itoa(i))
		f.buf.WriteByte('\t')
		f.buf.WriteString(strconv.FormatFloat(float64(i)*1.5, 'g', -1, 64))
		f.buf.WriteByte('\t')
		f.buf.WriteString(strconv.Itoa(okv))
		f.buf.WriteByte('\n')
	}
	if f.buf.Len() == 0 {
		return 0, io.EOF
	}
	return f.buf.Read(p)
}

func main() {
	env := func(k, d string) string {
		if v := os.Getenv(k); v != "" {
			return v
		}
		return d
	}
	dsn := fmt.Sprintf("%s:%s@tcp(%s:%s)/%s?tls=false&allowAllFiles=false",
		env("MYSQL_USER", "root"), env("MYSQL_PASSWORD", ""), env("MYSQL_HOST", "127.0.0.1"), env("MYSQL_PORT", "3306"), env("MYSQL_DB", "bench"))
	db, err := sql.Open("mysql", dsn)
	must(err)
	db.SetMaxOpenConns(1)
	db.SetMaxIdleConns(1)
	conn := db
	only := os.Getenv("ONLY")

	pointStmt, err := conn.Prepare("select ? + 1 as n")
	must(err)
	rowsStmt, err := conn.Prepare("select id, name, price, ok from bench_rows")
	must(err)

	best := func(name string, f func()) {
		if only != "" && only != name {
			return
		}
		fastest := time.Hour
		for k := 0; k < 5; k++ {
			t := time.Now()
			f()
			if d := time.Since(t); d < fastest {
				fastest = d
			}
		}
		fmt.Printf("%s %.1f\n", name, float64(fastest.Microseconds())/1000)
	}

	best("point", func() {
		for i := 0; i < 20000; i++ {
			var n int64
			must(pointStmt.QueryRow(i).Scan(&n))
			if n != int64(i)+1 {
				os.Exit(2)
			}
		}
	})

	best("rows", func() {
		for k := 0; k < 10; k++ {
			rows, err := rowsStmt.Query()
			must(err)
			var sum int64
			for rows.Next() {
				var id int32
				var name sql.RawBytes // the driver's own buffer: no copy, no allocation
				var price float64
				var ok bool
				must(rows.Scan(&id, &name, &price, &ok))
				sum += int64(id)
			}
			must(rows.Err())
			rows.Close()
			if sum != 5000050000 {
				os.Exit(3)
			}
		}
	})

	best("rows-all", func() {
		for k := 0; k < 10; k++ {
			rows, err := rowsStmt.Query()
			must(err)
			items := make([]item, 0, 100000)
			for rows.Next() {
				var it item
				must(rows.Scan(&it.id, &it.name, &it.price, &it.ok))
				items = append(items, it)
			}
			must(rows.Err())
			rows.Close()
			var sum int64
			for _, it := range items {
				sum += int64(it.id)
			}
			if sum != 5000050000 {
				os.Exit(3)
			}
		}
	})

	// by name: database/sql scans by position; the columns' names are looked up once
	// per result, as the struct fields of queryAs are
	best("rows-named", func() {
		for k := 0; k < 10; k++ {
			rows, err := rowsStmt.Query()
			must(err)
			cols, err := rows.Columns()
			must(err)
			idx := map[string]int{}
			for i, c := range cols {
				idx[c] = i
			}
			var sum int64
			for rows.Next() {
				var it item
				var name sql.RawBytes // the driver's own buffer, as in rows
				dest := make([]any, 4)
				dest[idx["id"]] = &it.id
				dest[idx["name"]] = &name
				dest[idx["price"]] = &it.price
				dest[idx["ok"]] = &it.ok
				must(rows.Scan(dest...))
				sum += int64(it.id)
			}
			must(rows.Err())
			rows.Close()
			if sum != 5000050000 {
				os.Exit(3)
			}
		}
	})

	insertStmt, err := conn.Prepare("insert into bench_items values (?, ?, ?, ?)")
	must(err)
	best("insert", func() {
		_, err := conn.Exec("truncate bench_items")
		must(err)
		tx, err := conn.Begin()
		must(err)
		st := tx.Stmt(insertStmt)
		for i := 0; i < 10000; i++ {
			_, err := st.Exec(i, "item "+strconv.Itoa(i), float64(i)*1.5, i%2 == 0)
			must(err)
		}
		must(tx.Commit())
	})

	// database/sql cannot pipeline: the same statements, one round trip each
	best("batch", func() {
		_, err := conn.Exec("truncate bench_items")
		must(err)
		tx, err := conn.Begin()
		must(err)
		st := tx.Stmt(insertStmt)
		for b := 0; b < 10; b++ {
			for j := 0; j < 1000; j++ {
				i := b*1000 + j
				_, err := st.Exec(i, "item "+strconv.Itoa(i), float64(i)*1.5, i%2 == 0)
				must(err)
			}
		}
		must(tx.Commit())
	})

	best("load", func() {
		_, err := conn.Exec("truncate bench_items")
		must(err)
		mysql.RegisterReaderHandler("rows", func() io.Reader { return &feed{} })
		r, err := conn.Exec("load data local infile 'Reader::rows' into table bench_items character set binary fields terminated by '\\t' lines terminated by '\\n'")
		must(err)
		if n, _ := r.RowsAffected(); n != 200000 {
			os.Exit(6)
		}
	})
}
