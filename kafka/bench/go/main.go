// The workloads of bench/README.md with franz-go.
package main

import (
	"context"
	"fmt"
	"os"
	"sort"
	"strings"
	"time"

	"github.com/twmb/franz-go/pkg/kadm"
	"github.com/twmb/franz-go/pkg/kgo"
)

func addr() []string {
	a := os.Getenv("KAFKA_ADDR")
	if a == "" {
		a = "127.0.0.1:19092"
	}
	return strings.Split(a, ",")
}

func must(err error) {
	if err != nil {
		fmt.Fprintln(os.Stderr, "error:", err)
		os.Exit(1)
	}
}

func result(w string, n int, secs float64, extra string) {
	fmt.Printf("RESULT workload=%s n=%d secs=%f%s\n", w, n, secs, extra)
}

func topicName(w string) string {
	return fmt.Sprintf("bench-%s-%d", w, time.Now().UnixNano()%1000000000)
}

func makeTopic(topic string, parts int) *kadm.Client {
	cl, err := kgo.NewClient(kgo.SeedBrokers(addr()...))
	must(err)
	adm := kadm.NewClient(cl)
	_, err = adm.CreateTopic(context.Background(), int32(parts), 1, nil, topic)
	must(err)
	return adm
}

func dropTopic(adm *kadm.Client, topic string) {
	_, _ = adm.DeleteTopics(context.Background(), topic)
	adm.Close()
}

func producer(acks1 bool) *kgo.Client {
	opts := []kgo.Opt{
		kgo.SeedBrokers(addr()...),
		kgo.ProducerBatchMaxBytes(131072),
		kgo.ProducerLinger(5 * time.Millisecond),
		kgo.MaxBufferedRecords(10000000),
		kgo.MaxBufferedBytes(64 << 20),
		kgo.ProducerBatchCompression(kgo.NoCompression()),
	}
	if acks1 {
		// (franz-go allows only one request on the way per broker with idempotence on)
		opts = append(opts, kgo.RequiredAcks(kgo.LeaderAck()), kgo.DisableIdempotentWrite(), kgo.MaxProduceRequestsInflightPerBroker(5))
	} else {
		opts = append(opts, kgo.RequiredAcks(kgo.AllISRAcks()))
	}
	cl, err := kgo.NewClient(opts...)
	must(err)
	return cl
}

func payload(size int) []byte {
	b := make([]byte, size)
	for i := range b {
		b[i] = 'x'
	}
	return b
}

func produceBench(w string, n, size int, acks1 bool) {
	topic := topicName(w)
	adm := makeTopic(topic, 3)
	defer dropTopic(adm, topic)
	cl := producer(acks1)
	defer cl.Close()
	val := payload(size)
	ctx := context.Background()
	// warm up the connections
	must(cl.ProduceSync(ctx, &kgo.Record{Topic: topic, Value: val}).FirstErr())
	var firstErr error
	start := time.Now()
	for i := 0; i < n; i++ {
		cl.Produce(ctx, &kgo.Record{Topic: topic, Value: val}, func(_ *kgo.Record, err error) {
			if err != nil && firstErr == nil {
				firstErr = err
			}
		})
	}
	must(cl.Flush(ctx))
	secs := time.Since(start).Seconds()
	must(firstErr)
	result(w, n, secs, "")
}

func fill(topic string, n, size int) {
	cl := producer(true)
	defer cl.Close()
	val := payload(size)
	ctx := context.Background()
	for i := 0; i < n; i++ {
		cl.Produce(ctx, &kgo.Record{Topic: topic, Value: val}, nil)
	}
	must(cl.Flush(ctx))
}

func consumeBench(w string, n, size int) {
	topic := topicName(w)
	adm := makeTopic(topic, 3)
	defer dropTopic(adm, topic)
	fill(topic, n, size)
	cl, err := kgo.NewClient(
		kgo.SeedBrokers(addr()...),
		kgo.ConsumePartitions(map[string]map[int32]kgo.Offset{topic: {0: kgo.NewOffset().AtStart(), 1: kgo.NewOffset().AtStart(), 2: kgo.NewOffset().AtStart()}}),
	)
	must(err)
	defer cl.Close()
	ctx, cancel := context.WithTimeout(context.Background(), 120*time.Second)
	defer cancel()
	got := 0
	start := time.Now()
	for got < n {
		fs := cl.PollFetches(ctx)
		if ctx.Err() != nil {
			must(fmt.Errorf("timed out with %d of %d", got, n))
		}
		must(fs.Err0())
		fs.EachRecord(func(r *kgo.Record) { got++ })
	}
	result(w, n, time.Since(start).Seconds(), "")
}

func latencyBench(w string, n int) {
	topic := topicName(w)
	adm := makeTopic(topic, 1)
	defer dropTopic(adm, topic)
	pc, err := kgo.NewClient(kgo.SeedBrokers(addr()...), kgo.RequiredAcks(kgo.LeaderAck()), kgo.DisableIdempotentWrite(), kgo.ProducerLinger(0))
	must(err)
	defer pc.Close()
	cc, err := kgo.NewClient(kgo.SeedBrokers(addr()...), kgo.ConsumePartitions(map[string]map[int32]kgo.Offset{topic: {0: kgo.NewOffset().AtEnd()}}))
	must(err)
	defer cc.Close()
	ctx := context.Background()
	// make sure both are connected and the consumer sits at the end
	must(pc.ProduceSync(ctx, &kgo.Record{Topic: topic, Value: []byte("warm")}).FirstErr())
	for got := 0; got < 1; {
		fs := cc.PollFetches(ctx)
		must(fs.Err0())
		fs.EachRecord(func(r *kgo.Record) { got++ })
	}
	val := payload(100)
	warm := 500
	lat := make([]float64, 0, n)
	for i := 0; i < n+warm; i++ {
		t0 := time.Now()
		pc.Produce(ctx, &kgo.Record{Topic: topic, Value: val}, nil)
		tctx, cancel := context.WithTimeout(ctx, 10*time.Second)
		for got := 0; got < 1; {
			fs := cc.PollFetches(tctx)
			if tctx.Err() != nil {
				must(fmt.Errorf("no record after 10s at message %d", i))
			}
			must(fs.Err0())
			fs.EachRecord(func(r *kgo.Record) { got++ })
		}
		cancel()
		if i >= warm {
			lat = append(lat, float64(time.Since(t0).Microseconds()))
		}
	}
	sort.Float64s(lat)
	total := 0.0
	for _, x := range lat {
		total += x
	}
	result(w, n, total/1e6, fmt.Sprintf(" p50_us=%.0f p99_us=%.0f", lat[len(lat)/2], lat[len(lat)*99/100]))
}

func startup() {
	start := time.Now()
	cl, err := kgo.NewClient(kgo.SeedBrokers(addr()...))
	must(err)
	_, err = kadm.NewClient(cl).ListTopics(context.Background())
	must(err)
	cl.Close()
	result("startup", 1, time.Since(start).Seconds(), "")
}

func main() {
	if len(os.Args) < 2 {
		must(fmt.Errorf("usage: bench workload"))
	}
	switch w := os.Args[1]; w {
	case "startup":
		startup()
	case "prod-small-a1":
		produceBench(w, 2000000, 16, true)
	case "prod-small-all":
		produceBench(w, 2000000, 16, false)
	case "prod-1k-a1":
		produceBench(w, 300000, 1024, true)
	case "prod-1k-all":
		produceBench(w, 300000, 1024, false)
	case "consume-small":
		consumeBench(w, 2000000, 16)
	case "consume-1k":
		consumeBench(w, 300000, 1024)
	case "latency":
		latencyBench(w, 5000)
	default:
		must(fmt.Errorf("unknown workload %s", w))
	}
}
