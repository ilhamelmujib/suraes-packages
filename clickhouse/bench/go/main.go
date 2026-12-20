// The benchmark workloads for ch-go (github.com/ClickHouse/ch-go), the same as
// ../suraes/src/main.sur: `chbench <workload>` prints `RESULT workload=… n=… secs=…`.
package main

import (
	"context"
	"fmt"
	"io"
	"os"
	"strings"
	"sync"
	"time"

	"github.com/ClickHouse/ch-go"
	"github.com/ClickHouse/ch-go/chpool"
	"github.com/ClickHouse/ch-go/proto"
)

const (
	scanU64          = 10_000_000
	scanMixed        = 1_000_000
	insertU64Block   = 1_000_000
	insertU64Blocks  = 10
	insertMixedBlock = 100_000
	insertMixedBlocks = 10
	pings            = 20_000
	selects          = 10_000
	parTasks         = 16
	parEach          = 1_000
)

func opts(lz4 bool) ch.Options {
	addr := os.Getenv("CH_ADDR")
	if addr == "" {
		addr = "127.0.0.1:19000"
	}
	o := ch.Options{Address: addr, Password: os.Getenv("CH_PASSWORD")}
	if lz4 {
		o.Compression = ch.CompressionLZ4
	}
	return o
}

func report(w string, n int, secs float64, check uint64) {
	fmt.Printf("RESULT workload=%s n=%d secs=%f check=%d\n", w, n, secs, check)
}

func must(err error) {
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}

type mixed struct {
	id    proto.ColUInt64
	name  proto.ColStr
	ts    proto.ColDateTime
	score *proto.ColNullable[float64]
	tags  *proto.ColArr[string]
}

func mixedBlock(k int) *mixed {
	m := &mixed{
		score: proto.NewColNullable[float64](new(proto.ColFloat64)),
		tags:  proto.NewArray[string](new(proto.ColStr)),
	}
	for i := 0; i < insertMixedBlock; i++ {
		v := k*insertMixedBlock + i
		m.id.Append(uint64(v))
		m.name.Append(fmt.Sprintf("name-%d", v))
		m.ts.Append(time.Unix(int64(1700000000+v), 0))
		if v%3 == 0 {
			m.score.Append(proto.Null[float64]())
		} else {
			m.score.Append(proto.NewNullable(float64(v) / 3.0))
		}
		m.tags.Append([]string{fmt.Sprintf("t%d", v%100), "x"})
	}
	return m
}

func main() {
	ctx := context.Background()
	w := "ping"
	if len(os.Args) > 1 {
		w = os.Args[1]
	}
	lz4 := strings.HasSuffix(w, "-lz4")
	if w == "par-select1" {
		p, err := chpool.Dial(ctx, chpool.Options{ClientOptions: opts(false), MaxConns: parTasks, MinConns: parTasks})
		must(err)
		var wg sync.WaitGroup
		for i := 0; i < parTasks; i++ {
			wg.Add(1)
			go func() { defer wg.Done(); must(p.Ping(ctx)) }()
		}
		wg.Wait()
		t0 := time.Now()
		for i := 0; i < parTasks; i++ {
			wg.Add(1)
			go func() {
				defer wg.Done()
				for j := 0; j < parEach; j++ {
					var one proto.ColUInt8
					must(p.Do(ctx, ch.Query{Body: "SELECT 1", Result: proto.Results{{Name: "1", Data: &one}}}))
					if one.Rows() != 1 {
						panic("one row")
					}
				}
			}()
		}
		wg.Wait()
		report(w, parTasks*parEach, time.Since(t0).Seconds(), 0)
		p.Close()
		return
	}
	c, err := ch.Dial(ctx, opts(lz4))
	must(err)
	defer c.Close()
	switch w {
	case "ping":
		t0 := time.Now()
		for i := 0; i < pings; i++ {
			must(c.Ping(ctx))
		}
		report(w, pings, time.Since(t0).Seconds(), 0)
	case "select1":
		var s uint64
		t0 := time.Now()
		for i := 0; i < selects; i++ {
			var one proto.ColUInt8
			must(c.Do(ctx, ch.Query{Body: "SELECT 1", Result: proto.Results{{Name: "1", Data: &one}}}))
			s += uint64(one[0])
		}
		report(w, selects, time.Since(t0).Seconds(), s)
	case "scan-u64", "scan-u64-lz4":
		var sum uint64
		rows := 0
		var col proto.ColUInt64
		t0 := time.Now()
		must(c.Do(ctx, ch.Query{
			Body:   fmt.Sprintf("SELECT number FROM system.numbers LIMIT %d", scanU64),
			Result: proto.Results{{Name: "number", Data: &col}},
			OnResult: func(ctx context.Context, b proto.Block) error {
				var s uint64
				for _, v := range col {
					s += v
				}
				sum += s
				rows += b.Rows
				col.Reset()
				return nil
			},
		}))
		report(w, rows, time.Since(t0).Seconds(), sum)
	case "scan-mixed", "scan-mixed-lz4":
		var (
			id    proto.ColUInt64
			name  proto.ColStr
			ts    proto.ColDateTime
			score = proto.NewColNullable[float64](new(proto.ColFloat64))
			tags  = proto.NewArray[string](new(proto.ColStr))
			check uint64
			rows  int
		)
		t0 := time.Now()
		must(c.Do(ctx, ch.Query{
			Body: fmt.Sprintf("SELECT number AS id, toString(number) AS name, toDateTime(1700000000 + number, 'UTC') AS ts, if(number %% 3 = 0, NULL, number / 3) AS score, [toString(number %% 100), 'x'] AS tags FROM numbers(%d)", scanMixed),
			Result: proto.Results{
				{Name: "id", Data: &id},
				{Name: "name", Data: &name},
				{Name: "ts", Data: &ts},
				{Name: "score", Data: score},
				{Name: "tags", Data: tags},
			},
			OnResult: func(ctx context.Context, b proto.Block) error {
				var s uint64
				vals := score.Values.(*proto.ColFloat64)
				for i := 0; i < b.Rows; i++ {
					s += id[i]
					s += uint64(ts.Data[i])
					if score.Nulls[i] == 0 {
						s += uint64(int64((*vals)[i]))
					}
				}
				s += uint64(len(name.Buf))
				inner := tags.Data.(*proto.ColStr)
				s += uint64(len(inner.Buf) + inner.Rows())
				check += s
				rows += b.Rows
				id.Reset()
				name.Reset()
				ts.Reset()
				score.Reset()
				tags.Reset()
				return nil
			},
		}))
		report(w, rows, time.Since(t0).Seconds(), check)
	case "insert-u64", "insert-u64-lz4":
		must(c.Do(ctx, ch.Query{Body: "CREATE TABLE IF NOT EXISTS bench_u64 (x UInt64) ENGINE = Null"}))
		blocks := make([]proto.ColUInt64, insertU64Blocks)
		for k := range blocks {
			blocks[k] = make(proto.ColUInt64, insertU64Block)
			for i := range blocks[k] {
				blocks[k][i] = uint64(k*insertU64Block + i)
			}
		}
		input := proto.Input{{Name: "x", Data: &blocks[0]}}
		k := 0
		t0 := time.Now()
		must(c.Do(ctx, ch.Query{
			Body:  input.Into("bench_u64"),
			Input: input,
			OnInput: func(ctx context.Context) error {
				k++
				if k == len(blocks) {
					input[0].Data = new(proto.ColUInt64)
					return io.EOF
				}
				input[0].Data = &blocks[k]
				return nil
			},
		}))
		report(w, insertU64Block*insertU64Blocks, time.Since(t0).Seconds(), 0)
	case "insert-mixed", "insert-mixed-lz4":
		must(c.Do(ctx, ch.Query{Body: "CREATE TABLE IF NOT EXISTS bench_mixed (id UInt64, name String, ts DateTime('UTC'), score Nullable(Float64), tags Array(String)) ENGINE = Null"}))
		blocks := make([]*mixed, insertMixedBlocks)
		for k := range blocks {
			blocks[k] = mixedBlock(k)
		}
		set := func(input proto.Input, m *mixed) {
			input[0].Data = &m.id
			input[1].Data = &m.name
			input[2].Data = &m.ts
			input[3].Data = m.score
			input[4].Data = m.tags
		}
		input := make(proto.Input, 5)
		for i, n := range []string{"id", "name", "ts", "score", "tags"} {
			input[i].Name = n
		}
		set(input, blocks[0])
		k := 0
		t0 := time.Now()
		must(c.Do(ctx, ch.Query{
			Body:  input.Into("bench_mixed"),
			Input: input,
			OnInput: func(ctx context.Context) error {
				k++
				if k == len(blocks) {
					set(input, mixedBlock(0))
					for _, col := range input {
						col.Data.(proto.Resettable).Reset()
					}
					return io.EOF
				}
				set(input, blocks[k])
				return nil
			},
		}))
		report(w, insertMixedBlock*insertMixedBlocks, time.Since(t0).Seconds(), 0)
	default:
		must(fmt.Errorf("unknown workload %s", w))
	}
}
