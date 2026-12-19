// The workloads of bench/README.md with librdkafka (confluent-kafka-go).
package main

import (
	"context"
	"fmt"
	"os"
	"sort"
	"time"

	"github.com/confluentinc/confluent-kafka-go/v2/kafka"
)

func addr() string {
	a := os.Getenv("KAFKA_ADDR")
	if a == "" {
		a = "127.0.0.1:19092"
	}
	return a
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

func makeTopic(topic string, parts int) *kafka.AdminClient {
	adm, err := kafka.NewAdminClient(&kafka.ConfigMap{"bootstrap.servers": addr()})
	must(err)
	ctx, cancel := context.WithTimeout(context.Background(), 30*time.Second)
	defer cancel()
	rs, err := adm.CreateTopics(ctx, []kafka.TopicSpecification{{Topic: topic, NumPartitions: parts, ReplicationFactor: 1}})
	must(err)
	for _, r := range rs {
		if r.Error.Code() != kafka.ErrNoError {
			must(r.Error)
		}
	}
	return adm
}

func dropTopic(adm *kafka.AdminClient, topic string) {
	ctx, cancel := context.WithTimeout(context.Background(), 30*time.Second)
	defer cancel()
	_, _ = adm.DeleteTopics(ctx, []string{topic})
	adm.Close()
}

func producer(acks1 bool, linger int) *kafka.Producer {
	cfg := &kafka.ConfigMap{
		"bootstrap.servers":                     addr(),
		"linger.ms":                             linger,
		"batch.size":                            131072,
		"queue.buffering.max.messages":          10000000,
		"queue.buffering.max.kbytes":            65536,
		"compression.type":                      "none",
		"max.in.flight.requests.per.connection": 5,
	}
	if acks1 {
		_ = cfg.SetKey("acks", "1")
		_ = cfg.SetKey("enable.idempotence", false)
	} else {
		_ = cfg.SetKey("acks", "all")
		_ = cfg.SetKey("enable.idempotence", true)
	}
	p, err := kafka.NewProducer(cfg)
	must(err)
	return p
}

func payload(size int) []byte {
	b := make([]byte, size)
	for i := range b {
		b[i] = 'x'
	}
	return b
}

// produces n records and waits until every delivery report is in
func produceN(p *kafka.Producer, topic string, n int, val []byte) {
	delivered := 0
	var firstErr error
	done := make(chan struct{})
	go func() {
		for e := range p.Events() {
			if m, ok := e.(*kafka.Message); ok {
				if m.TopicPartition.Error != nil && firstErr == nil {
					firstErr = m.TopicPartition.Error
				}
				delivered++
				if delivered == n {
					close(done)
					return
				}
			}
		}
	}()
	for i := 0; i < n; i++ {
		for {
			err := p.Produce(&kafka.Message{TopicPartition: kafka.TopicPartition{Topic: &topic, Partition: kafka.PartitionAny}, Value: val}, nil)
			if err == nil {
				break
			}
			if e, ok := err.(kafka.Error); ok && e.Code() == kafka.ErrQueueFull {
				time.Sleep(time.Millisecond)
				continue
			}
			must(err)
		}
	}
	<-done
	must(firstErr)
}

func produceBench(w string, n, size int, acks1 bool) {
	topic := topicName(w)
	adm := makeTopic(topic, 3)
	defer dropTopic(adm, topic)
	p := producer(acks1, 5)
	defer p.Close()
	val := payload(size)
	produceN(p, topic, 1, val) // warm up the connections
	start := time.Now()
	produceN(p, topic, n, val)
	result(w, n, time.Since(start).Seconds(), "")
}

func consumeBench(w string, n, size int) {
	topic := topicName(w)
	adm := makeTopic(topic, 3)
	defer dropTopic(adm, topic)
	p := producer(true, 5)
	produceN(p, topic, n, payload(size))
	p.Close()
	c, err := kafka.NewConsumer(&kafka.ConfigMap{
		"bootstrap.servers":  addr(),
		"group.id":           "bench-" + topic,
		"enable.auto.commit": false,
		"fetch.max.bytes":    52428800,
	})
	must(err)
	defer c.Close()
	zero := kafka.Offset(kafka.OffsetBeginning)
	must(c.Assign([]kafka.TopicPartition{{Topic: &topic, Partition: 0, Offset: zero}, {Topic: &topic, Partition: 1, Offset: zero}, {Topic: &topic, Partition: 2, Offset: zero}}))
	got := 0
	deadline := time.Now().Add(120 * time.Second)
	start := time.Now()
	for got < n {
		if time.Now().After(deadline) {
			must(fmt.Errorf("timed out with %d of %d", got, n))
		}
		ev := c.Poll(100)
		switch e := ev.(type) {
		case *kafka.Message:
			if e.TopicPartition.Error != nil {
				must(e.TopicPartition.Error)
			}
			got++
		case kafka.Error:
			if e.IsFatal() {
				must(e)
			}
		}
	}
	result(w, n, time.Since(start).Seconds(), "")
}

func latencyBench(w string, n int) {
	topic := topicName(w)
	adm := makeTopic(topic, 1)
	defer dropTopic(adm, topic)
	p := producer(true, 0)
	defer p.Close()
	produceN(p, topic, 1, []byte("warm"))
	c, err := kafka.NewConsumer(&kafka.ConfigMap{
		"bootstrap.servers":  addr(),
		"group.id":           "bench-" + topic,
		"enable.auto.commit": false,
	})
	must(err)
	defer c.Close()
	must(c.Assign([]kafka.TopicPartition{{Topic: &topic, Partition: 0, Offset: kafka.Offset(kafka.OffsetEnd)}}))
	// the delivery reports are drained by a goroutine
	go func() {
		for range p.Events() {
		}
	}()
	// wait until the consumer has its position at the end
	for i := 0; i < 50; i++ {
		c.Poll(20)
	}
	val := payload(100)
	warm := 500
	lat := make([]float64, 0, n)
	for i := 0; i < n+warm; i++ {
		t0 := time.Now()
		must(p.Produce(&kafka.Message{TopicPartition: kafka.TopicPartition{Topic: &topic, Partition: 0}, Value: val}, nil))
		for got := false; !got; {
			if _, ok := c.Poll(1000).(*kafka.Message); ok {
				got = true
			}
		}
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
	adm, err := kafka.NewAdminClient(&kafka.ConfigMap{"bootstrap.servers": addr()})
	must(err)
	_, err = adm.GetMetadata(nil, true, 10000)
	must(err)
	adm.Close()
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
