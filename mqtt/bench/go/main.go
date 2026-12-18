// The workloads of bench/README.md with paho.mqtt.golang (MQTT 3.1.1) and eclipse/paho.golang
// (MQTT 5.0, selected with MQTT_VERSION=5).
package main

import (
	"fmt"
	"os"
	"sort"
	"strings"
)

func addr() string {
	if a := os.Getenv("MQTT_ADDR"); a != "" {
		return a
	}
	return "127.0.0.1:1883"
}

func result(w string, n int, secs float64, extra string) {
	fmt.Printf("RESULT workload=%s n=%d secs=%v%s\n", w, n, secs, extra)
}

func rttExtra(lat []float64) string {
	sort.Float64s(lat)
	sum := 0.0
	for _, l := range lat {
		sum += l
	}
	p := func(q int) float64 { return lat[len(lat)*q/100] }
	return fmt.Sprintf(" p50_us=%v p99_us=%v mean_us=%v", p(50), p(99), sum/float64(len(lat)))
}

type impl interface {
	publish(w string, n, size int, qos byte)
	pubsub(w string, n, size int, qos byte)
	rtt(w string, n int, qos byte)
	conns(n int)
	startup()
}

func main() {
	w := "startup"
	if len(os.Args) > 1 {
		w = os.Args[1]
	}
	var m impl = v4{}
	if os.Getenv("MQTT_VERSION") == "5" {
		m = v5{}
	}
	switch {
	case w == "startup":
		m.startup()
	case strings.HasPrefix(w, "pub-q"):
		var n, size int
		q := w[5] - '0'
		small := strings.HasSuffix(w, "small")
		size = 1024
		if small {
			size = 16
		}
		switch {
		case q == 0 && small:
			n = 2000000
		case q == 0:
			n = 500000
		case q == 1 && small:
			n = 500000
		case q == 1:
			n = 200000
		case small:
			n = 200000
		default:
			n = 100000
		}
		m.publish(w, n, size, q)
	case strings.HasPrefix(w, "pubsub-q"):
		q := w[8] - '0'
		small := strings.HasSuffix(w, "small")
		size, n := 1024, 0
		if small {
			size = 16
		}
		switch {
		case q == 0 && small:
			n = 500000
		case q == 0:
			n = 200000
		case small:
			n = 300000
		default:
			n = 100000
		}
		m.pubsub(w, n, size, q)
	case w == "rtt-q0":
		m.rtt(w, 20000, 0)
	case w == "rtt-q1":
		m.rtt(w, 20000, 1)
	case w == "conns":
		m.conns(1000)
	default:
		fmt.Fprintln(os.Stderr, "unknown workload", w)
		os.Exit(1)
	}
}
