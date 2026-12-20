// The cache workloads of ../README.md for otter v2, the fastest cache in Go.
//
//	gobench <workload> <data dir>
//
// Prints one line: name, operations, seconds, 0, 0, check (tab-separated).
package main

import (
	"encoding/binary"
	"fmt"
	"os"
	"path/filepath"
	"sync"
	"time"

	"github.com/maypok86/otter/v2"
)

func keys(dir, name string) []int64 {
	b, err := os.ReadFile(filepath.Join(dir, name))
	if err != nil {
		panic(err)
	}
	out := make([]int64, len(b)/8)
	for i := range out {
		out[i] = int64(binary.LittleEndian.Uint64(b[i*8:]))
	}
	return out
}

func newCache(n int) *otter.Cache[int64, int64] {
	return otter.Must(&otter.Options[int64, int64]{MaximumSize: n})
}

// parallel runs f(t) on `threads` goroutines and returns the seconds it took.
func parallel(threads int, f func(t int)) float64 {
	var wg sync.WaitGroup
	t0 := time.Now()
	for t := 0; t < threads; t++ {
		wg.Add(1)
		go func(t int) {
			defer wg.Done()
			f(t)
		}(t)
	}
	wg.Wait()
	return time.Since(t0).Seconds()
}

func read(dir string, threads, per int) (int, float64, int64) {
	ks := keys(dir, "read.bin")
	c := newCache(100_000)
	for i := int64(0); i < 100_000; i++ {
		c.Set(i, i)
	}
	sums := make([]int64, threads*16)
	secs := parallel(threads, func(t int) {
		var s int64
		j := t * 7919
		m := len(ks) - 1
		for i := 0; i < per; i++ {
			if v, ok := c.GetIfPresent(ks[(j+i)&m]); ok {
				s += v
			}
		}
		sums[t*16] = s
	})
	var total int64
	for t := 0; t < threads; t++ {
		total += sums[t*16]
	}
	return threads * per, secs, total
}

func mixed(dir string, threads, per int) (int, float64, int64) {
	ks := keys(dir, "read.bin")
	c := newCache(100_000)
	for i := int64(0); i < 100_000; i++ {
		c.Set(i, i)
	}
	sums := make([]int64, threads*16)
	secs := parallel(threads, func(t int) {
		var s int64
		j := t * 7919
		m := len(ks) - 1
		for i := 0; i < per; i++ {
			k := ks[(j+i)&m]
			if i&3 == 3 {
				c.Set(k, k)
			} else if v, ok := c.GetIfPresent(k); ok {
				s += v
			}
		}
		sums[t*16] = s
	})
	var total int64
	for t := 0; t < threads; t++ {
		total += sums[t*16]
	}
	return threads * per, secs, total
}

func write(dir string) (int, float64, int64) {
	ks := keys(dir, "trace.bin")
	c := newCache(100_000)
	t0 := time.Now()
	for _, k := range ks {
		c.Set(k, k)
	}
	return len(ks), time.Since(t0).Seconds(), int64(c.EstimatedSize())
}

// hits replays the trace through a cache of `size`: get, and set on a miss.
func hits(dir string, size int) (int, float64, int64) {
	ks := keys(dir, "trace.bin")
	c := newCache(size)
	var h int64
	t0 := time.Now()
	for _, k := range ks {
		if _, ok := c.GetIfPresent(k); ok {
			h++
		} else {
			c.Set(k, k)
		}
	}
	return len(ks), time.Since(t0).Seconds(), h
}

func memory(dir string) (int, float64, int64) {
	const n = 1_000_000
	c := newCache(n)
	t0 := time.Now()
	for i := int64(0); i < n; i++ {
		c.Set(i, i)
	}
	secs := time.Since(t0).Seconds()
	var s int64
	for i := int64(0); i < n; i += 1000 {
		if v, ok := c.GetIfPresent(i); ok {
			s += v
		}
	}
	return n, secs, s
}

func main() {
	w, dir := os.Args[1], os.Args[2]
	var ops int
	var secs float64
	var check int64
	switch w {
	case "read1":
		ops, secs, check = read(dir, 1, 20_000_000)
	case "read8":
		ops, secs, check = read(dir, 8, 10_000_000)
	case "mixed8":
		ops, secs, check = mixed(dir, 8, 5_000_000)
	case "write1":
		ops, secs, check = write(dir)
	case "hits10k":
		ops, secs, check = hits(dir, 10_000)
	case "hits100k":
		ops, secs, check = hits(dir, 100_000)
	case "memory":
		ops, secs, check = memory(dir)
	default:
		panic("unknown workload " + w)
	}
	fmt.Printf("%s\t%d\t%.6f\t0\t0\t%d\n", w, ops, secs, check)
}
