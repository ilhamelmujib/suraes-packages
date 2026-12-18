// The workloads of bench/README.md with nats.go.
package main

import (
	"fmt"
	"os"
	"sort"
	"sync/atomic"
	"time"

	"github.com/nats-io/nats.go"
)

func url() string {
	if u := os.Getenv("NATS_URL"); u != "" {
		return u
	}
	return "nats://127.0.0.1:14222"
}

func must(err error) {
	if err != nil {
		fmt.Fprintln(os.Stderr, "error:", err)
		os.Exit(1)
	}
}

func result(w string, n int, secs float64, extra string) {
	fmt.Printf("RESULT workload=%s n=%d secs=%.6f%s\n", w, n, secs, extra)
}

func pub(w string, n, size int) {
	nc, err := nats.Connect(url())
	must(err)
	data := make([]byte, size)
	for i := range data {
		data[i] = 120
	}
	start := time.Now()
	for i := 0; i < n; i++ {
		must(nc.Publish("bench.pub", data))
	}
	must(nc.Flush())
	result(w, n, time.Since(start).Seconds(), "")
	nc.Close()
}

func pubsub(w string, n, size int) {
	sc, err := nats.Connect(url())
	must(err)
	pc, err := nats.Connect(url())
	must(err)
	data := make([]byte, size)
	for i := range data {
		data[i] = 120
	}
	var got int64
	done := make(chan struct{})
	sub, err := sc.Subscribe("bench.ps", func(m *nats.Msg) {
		if atomic.AddInt64(&got, 1) == int64(n) {
			close(done)
		}
	})
	must(err)
	must(sub.SetPendingLimits(-1, -1))
	must(sc.Flush())
	start := time.Now()
	for i := 0; i < n; i++ {
		must(pc.Publish("bench.ps", data))
	}
	must(pc.Flush())
	select {
	case <-done:
	case <-time.After(60 * time.Second):
		fmt.Fprintln(os.Stderr, "timeout: got", atomic.LoadInt64(&got))
		os.Exit(1)
	}
	result(w, n, time.Since(start).Seconds(), "")
	sc.Close()
	pc.Close()
}

func reqrep(n int) {
	nc, err := nats.Connect(url())
	must(err)
	data := []byte("0123456789abcdef")
	for i := 0; i < 1000; i++ {
		_, err := nc.Request("bench.echo", data, 2*time.Second)
		must(err)
	}
	lat := make([]float64, n)
	start := time.Now()
	for i := 0; i < n; i++ {
		t := time.Now()
		_, err := nc.Request("bench.echo", data, 2*time.Second)
		must(err)
		lat[i] = float64(time.Since(t).Nanoseconds()) / 1000.0
	}
	secs := time.Since(start).Seconds()
	sort.Float64s(lat)
	sum := 0.0
	for _, l := range lat {
		sum += l
	}
	result("reqrep", n, secs, fmt.Sprintf(" p50_us=%.1f p99_us=%.1f mean_us=%.1f", lat[n/2], lat[n*99/100], sum/float64(n)))
	nc.Close()
}

func startup() {
	t := time.Now()
	nc, err := nats.Connect(url())
	must(err)
	must(nc.Flush())
	result("startup", 1, time.Since(t).Seconds(), "")
	nc.Close()
}

func echo() {
	nc, err := nats.Connect(url())
	must(err)
	_, err = nc.Subscribe("bench.echo", func(m *nats.Msg) { m.Respond(m.Data) })
	must(err)
	must(nc.Flush())
	fmt.Println("READY")
	select {}
}

func main() {
	w := "startup"
	if len(os.Args) > 1 {
		w = os.Args[1]
	}
	switch w {
	case "startup":
		startup()
	case "pub-small":
		pub(w, 2000000, 16)
	case "pub-1k":
		pub(w, 500000, 1024)
	case "pubsub-small":
		pubsub(w, 500000, 16)
	case "pubsub-1k":
		pubsub(w, 200000, 1024)
	case "reqrep":
		reqrep(20000)
	case "echo-server":
		echo()
	default:
		fmt.Fprintln(os.Stderr, "unknown workload", w)
		os.Exit(2)
	}
}
