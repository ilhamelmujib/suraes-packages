// amqp091-go benchmark client. Usage: bench <workload> <count> <size>
//
// Workloads: publish confirm consume consume-auto rpc startup
// Also: bench fill <count> <size> (pre-fills bench.q; used by run.py).
package main

import (
	"context"
	"fmt"
	"os"
	"sort"
	"strconv"
	"time"

	amqp "github.com/rabbitmq/amqp091-go"
)

const queue = "bench.q"
const window = 1000

func die(err error) {
	if err != nil {
		fmt.Fprintln(os.Stderr, "error:", err)
		os.Exit(1)
	}
}

func url() string {
	if u := os.Getenv("AMQP_URL"); u != "" {
		return u
	}
	return "amqp://guest:guest@127.0.0.1:35672/%2f"
}

func line(n int, d time.Duration, p50, p99 time.Duration) {
	s := d.Seconds()
	fmt.Printf("ok msgs=%d secs=%.4f rate=%.0f p50_us=%d p99_us=%d\n", n, s, float64(n)/s, p50.Microseconds(), p99.Microseconds())
}

func setup() (*amqp.Connection, *amqp.Channel) {
	conn, err := amqp.Dial(url())
	die(err)
	ch, err := conn.Channel()
	die(err)
	return conn, ch
}

func declare(ch *amqp.Channel, name string, purge bool) {
	_, err := ch.QueueDeclare(name, true, false, false, false, nil)
	die(err)
	if purge {
		_, err = ch.QueuePurge(name, false)
		die(err)
	}
}

func publish(ch *amqp.Channel, count int, body []byte) {
	ctx := context.Background()
	for i := 0; i < count; i++ {
		die(ch.PublishWithContext(ctx, "", queue, false, false, amqp.Publishing{Body: body}))
	}
}

func main() {
	if len(os.Args) < 2 {
		die(fmt.Errorf("usage: bench <workload> <count> <size>"))
	}
	w := os.Args[1]
	count, size := 0, 0
	if len(os.Args) > 3 {
		count, _ = strconv.Atoi(os.Args[2])
		size, _ = strconv.Atoi(os.Args[3])
	}
	body := make([]byte, size)
	for i := range body {
		body[i] = 'x'
	}
	switch w {
	case "fill":
		conn, ch := setup()
		declare(ch, queue, true)
		die(ch.Confirm(false))
		conf := ch.NotifyPublish(make(chan amqp.Confirmation, window+10))
		sem := make(chan struct{}, window)
		done := make(chan struct{})
		go func() {
			for i := 0; i < count; i++ {
				<-conf
				<-sem
			}
			close(done)
		}()
		for i := 0; i < count; i++ {
			sem <- struct{}{}
			die(ch.PublishWithContext(context.Background(), "", queue, false, false, amqp.Publishing{Body: body}))
		}
		<-done
		conn.Close()
	case "publish":
		conn, ch := setup()
		declare(ch, queue, true)
		t := time.Now()
		publish(ch, count, body)
		_, err := ch.QueueDeclarePassive(queue, false, false, false, false, nil)
		die(err)
		line(count, time.Since(t), 0, 0)
		conn.Close()
	case "confirm":
		conn, ch := setup()
		declare(ch, queue, true)
		die(ch.Confirm(false))
		conf := ch.NotifyPublish(make(chan amqp.Confirmation, window+10))
		sem := make(chan struct{}, window)
		done := make(chan struct{})
		go func() {
			for i := 0; i < count; i++ {
				c := <-conf
				if !c.Ack {
					die(fmt.Errorf("nack"))
				}
				<-sem
			}
			close(done)
		}()
		t := time.Now()
		for i := 0; i < count; i++ {
			sem <- struct{}{}
			die(ch.PublishWithContext(context.Background(), "", queue, false, false, amqp.Publishing{Body: body}))
		}
		<-done
		line(count, time.Since(t), 0, 0)
		conn.Close()
	case "consume", "consume-auto":
		conn, ch := setup()
		auto := w == "consume-auto"
		if !auto {
			die(ch.Qos(window, 0, false))
		}
		t := time.Now()
		msgs, err := ch.Consume(queue, "", auto, false, false, false, nil)
		die(err)
		n := 0
		var last amqp.Delivery
		for d := range msgs {
			n++
			if !auto {
				last = d
				if n%100 == 0 {
					die(d.Ack(true))
				}
			}
			if n == count {
				if !auto && n%100 != 0 {
					die(last.Ack(true))
				}
				break
			}
		}
		line(n, time.Since(t), 0, 0)
		conn.Close()
	case "rpc":
		conn, ch := setup()
		rch, err := conn.Channel()
		die(err)
		_, err = rch.QueueDeclare("bench.rpc", true, false, false, false, nil)
		die(err)
		_, err = rch.QueuePurge("bench.rpc", false)
		die(err)
		reqs, err := rch.Consume("bench.rpc", "", true, false, false, false, nil)
		die(err)
		go func() {
			for d := range reqs {
				_ = rch.PublishWithContext(context.Background(), "", d.ReplyTo, false, false,
					amqp.Publishing{CorrelationId: d.CorrelationId, Body: d.Body})
			}
		}()
		replies, err := ch.Consume("amq.rabbitmq.reply-to", "", true, false, false, false, nil)
		die(err)
		lat := make([]time.Duration, 0, count)
		t := time.Now()
		for i := 0; i < count; i++ {
			s := time.Now()
			die(ch.PublishWithContext(context.Background(), "", "bench.rpc", false, false,
				amqp.Publishing{ReplyTo: "amq.rabbitmq.reply-to", CorrelationId: strconv.Itoa(i), Body: body}))
			<-replies
			lat = append(lat, time.Since(s))
		}
		el := time.Since(t)
		sort.Slice(lat, func(a, b int) bool { return lat[a] < lat[b] })
		line(count, el, lat[len(lat)/2], lat[len(lat)*99/100])
		conn.Close()
	case "startup":
		t := time.Now()
		conn, ch := setup()
		_, err := ch.QueueDeclare(queue, true, false, false, false, nil)
		die(err)
		conn.Close()
		line(1, time.Since(t), 0, 0)
	default:
		die(fmt.Errorf("unknown workload %s", w))
	}
}
