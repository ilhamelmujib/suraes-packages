// The workloads of ../RESULTS.md with database/sql. One process runs them all and prints
// "name ms checksum".
package main

import (
	"database/sql"
	"fmt"
	"os"
	"sync"
	"time"
)

const (
	rows    = 1000000
	points  = 100000
	inserts = 100000
	opens   = 2000
	tasks   = 8
	perTask = 25000
	fill    = "with recursive c(i) as (select 1 union all select i+1 from c where i < 1000000) " +
		"insert into t select i, (i*7)%1000, i*0.5, 'row-'||i from c"
	schema = "(id integer primary key, n integer not null, x real not null, s text not null)"
)

type rec struct {
	id, n int64
	x     float64
	s     string
}

func must(err error) {
	if err != nil {
		panic(err)
	}
}

func report(name string, t0 time.Time, check int64) {
	fmt.Printf("%s %.1f %d\n", name, float64(time.Since(t0).Microseconds())/1000.0, check)
}

func main() {
	var version string
	db, err := sql.Open(driverName, ":memory:")
	must(err)
	db.SetMaxOpenConns(1)
	must(db.QueryRow("select sqlite_version()").Scan(&version))
	fmt.Printf("# sqlite %s via %s\n", version, flavour)
	_, err = db.Exec("create table t " + schema)
	must(err)
	_, err = db.Exec(fill)
	must(err)

	// point
	t0 := time.Now()
	var sum int64
	st, err := db.Prepare("select n, x, s from t where id = ?")
	must(err)
	for i := int64(0); i < points; i++ {
		var n int64
		var x float64
		var s string
		must(st.QueryRow((i*7919)%rows + 1).Scan(&n, &x, &s))
		sum += n + int64(x) + int64(len(s))
	}
	st.Close()
	report("point", t0, sum)

	// insert
	_, err = db.Exec("create table u " + schema)
	must(err)
	t0 = time.Now()
	tx, err := db.Begin()
	must(err)
	ins, err := tx.Prepare("insert into u (id, n, x, s) values (?, ?, ?, ?)")
	must(err)
	for i := int64(0); i < inserts; i++ {
		_, err = ins.Exec(i+1, i%1000, float64(i)*0.5, fmt.Sprintf("row-%d", i))
		must(err)
	}
	ins.Close()
	must(tx.Commit())
	report("insert", t0, inserts)

	// scan
	t0 = time.Now()
	sum = 0
	r, err := db.Query("select id, n, x, s from t")
	must(err)
	for r.Next() {
		var id, n int64
		var x float64
		var s string
		must(r.Scan(&id, &n, &x, &s))
		sum += id + n + int64(x) + int64(len(s))
	}
	must(r.Err())
	r.Close()
	report("scan", t0, sum)

	// structs
	t0 = time.Now()
	recs := make([]rec, 0, rows)
	r, err = db.Query("select id, n, x, s from t")
	must(err)
	for r.Next() {
		var v rec
		must(r.Scan(&v.id, &v.n, &v.x, &v.s))
		recs = append(recs, v)
	}
	must(r.Err())
	r.Close()
	sum = 0
	for _, v := range recs {
		sum += v.id + v.n + int64(v.x) + int64(len(v.s))
	}
	recs = nil
	report("structs", t0, sum)

	// aggregate
	t0 = time.Now()
	sum = 0
	r, err = db.Query("select n, count(*), sum(x), avg(id) from t group by n order by n")
	must(err)
	for r.Next() {
		var n, c int64
		var s, a float64
		must(r.Scan(&n, &c, &s, &a))
		sum += n + c + int64(s)
	}
	r.Close()
	report("aggregate", t0, sum)
	db.Close()

	// open
	path := "/tmp/sqlite-bench-go.db"
	os.Remove(path)
	f, err := sql.Open(driverName, path)
	must(err)
	_, err = f.Exec("create table t " + schema)
	must(err)
	_, err = f.Exec(fill)
	must(err)
	f.Close()
	t0 = time.Now()
	sum = 0
	for i := 0; i < opens; i++ {
		c, err := sql.Open(driverName, "file:"+path+"?mode=ro")
		must(err)
		var n int64
		must(c.QueryRow("select n from t where id = 500").Scan(&n))
		sum += n
		c.Close()
	}
	report("open", t0, sum)

	// concurrent: a pool of 8 connections, 8 goroutines
	w, err := sql.Open(driverName, path)
	must(err)
	_, err = w.Exec("pragma journal_mode = wal")
	must(err)
	w.Close()
	pool, err := sql.Open(driverName, "file:"+path+"?mode=ro")
	must(err)
	pool.SetMaxOpenConns(tasks)
	pool.SetMaxIdleConns(tasks)
	t0 = time.Now()
	var wg sync.WaitGroup
	var mu sync.Mutex
	var total int64
	for k := 0; k < tasks; k++ {
		wg.Add(1)
		go func() {
			defer wg.Done()
			var local int64
			for i := int64(0); i < perTask; i++ {
				var n int64
				var x float64
				var s string
				must(pool.QueryRow("select n, x, s from t where id = ?", (i*7919)%rows+1).Scan(&n, &x, &s))
				local += n + int64(len(s))
			}
			mu.Lock()
			total += local
			mu.Unlock()
		}()
	}
	wg.Wait()
	report("concurrent", t0, total)
	pool.Close()
	os.Remove(path)
	os.Remove(path + "-wal")
	os.Remove(path + "-shm")
}
