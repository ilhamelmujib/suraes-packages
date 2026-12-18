package main

import (
	"context"
	"fmt"
	"net"
	"sync"
	"sync/atomic"
	"time"

	"github.com/eclipse/paho.golang/paho"
)

type v5 struct{}

func connect5(id string, on func(paho.PublishReceived) (bool, error)) *paho.Client {
	conn, err := net.Dial("tcp", addr())
	if err != nil {
		panic(err)
	}
	cfg := paho.ClientConfig{ClientID: id, Conn: conn}
	if on != nil {
		cfg.OnPublishReceived = []func(paho.PublishReceived) (bool, error){on}
	}
	c := paho.NewClient(cfg)
	ca, err := c.Connect(context.Background(), &paho.Connect{ClientID: id, KeepAlive: 60, CleanStart: true})
	if err != nil || ca.ReasonCode != 0 {
		panic(fmt.Sprint("connect: ", err, ca))
	}
	return c
}

func (v5) publish(w string, n, size int, qos byte) {
	c := connect5("bench-pub-"+w, nil)
	data := make([]byte, size)
	for i := range data {
		data[i] = 120
	}
	ctx := context.Background()
	start := time.Now()
	if qos == 0 {
		for i := 0; i < n; i++ {
			if _, err := c.Publish(ctx, &paho.Publish{Topic: "bench/pub", QoS: 0, Payload: data}); err != nil {
				panic(err)
			}
		}
	} else {
		// Publish at QoS 1 and 2 waits for the acknowledgement: many goroutines keep the window full
		var next int64
		var wg sync.WaitGroup
		for k := 0; k < 100; k++ {
			wg.Add(1)
			go func() {
				defer wg.Done()
				for atomic.AddInt64(&next, 1) <= int64(n) {
					if _, err := c.Publish(ctx, &paho.Publish{Topic: "bench/pub", QoS: qos, Payload: data}); err != nil {
						panic(err)
					}
				}
			}()
		}
		wg.Wait()
	}
	result(w, n, time.Since(start).Seconds(), "")
	c.Disconnect(&paho.Disconnect{ReasonCode: 0})
}

func (v5) pubsub(w string, n, size int, qos byte) {
	var got int64
	done := make(chan struct{})
	sc := connect5("bench-sub-"+w, func(p paho.PublishReceived) (bool, error) {
		if atomic.AddInt64(&got, 1) == int64(n) {
			close(done)
		}
		return true, nil
	})
	pc := connect5("bench-pub-"+w, nil)
	ctx := context.Background()
	if _, err := sc.Subscribe(ctx, &paho.Subscribe{Subscriptions: []paho.SubscribeOptions{{Topic: "bench/ps", QoS: qos}}}); err != nil {
		panic(err)
	}
	data := make([]byte, size)
	for i := range data {
		data[i] = 120
	}
	start := time.Now()
	go func() {
		if qos == 0 {
			for i := 0; i < n; i++ {
				pc.Publish(ctx, &paho.Publish{Topic: "bench/ps", QoS: 0, Payload: data})
			}
			return
		}
		var next int64
		var wg sync.WaitGroup
		for k := 0; k < 100; k++ {
			wg.Add(1)
			go func() {
				defer wg.Done()
				for atomic.AddInt64(&next, 1) <= int64(n) {
					pc.Publish(ctx, &paho.Publish{Topic: "bench/ps", QoS: qos, Payload: data})
				}
			}()
		}
		wg.Wait()
	}()
	<-done
	result(w, n, time.Since(start).Seconds(), "")
	sc.Disconnect(&paho.Disconnect{})
	pc.Disconnect(&paho.Disconnect{})
}

func (v5) rtt(w string, n int, qos byte) {
	ch := make(chan struct{}, 1)
	c := connect5("bench-rtt-"+w, func(p paho.PublishReceived) (bool, error) {
		ch <- struct{}{}
		return true, nil
	})
	ctx := context.Background()
	if _, err := c.Subscribe(ctx, &paho.Subscribe{Subscriptions: []paho.SubscribeOptions{{Topic: "bench/rtt", QoS: qos}}}); err != nil {
		panic(err)
	}
	data := []byte("0123456789abcdef")
	for i := 0; i < 1000; i++ {
		c.Publish(ctx, &paho.Publish{Topic: "bench/rtt", QoS: qos, Payload: data})
		<-ch
	}
	lat := make([]float64, 0, n)
	start := time.Now()
	for i := 0; i < n; i++ {
		t := time.Now()
		c.Publish(ctx, &paho.Publish{Topic: "bench/rtt", QoS: qos, Payload: data})
		<-ch
		lat = append(lat, float64(time.Since(t).Nanoseconds())/1000.0)
	}
	result(w, n, time.Since(start).Seconds(), rttExtra(lat))
	c.Disconnect(&paho.Disconnect{})
}

func (v5) conns(n int) {
	start := time.Now()
	var wg sync.WaitGroup
	cs := make([]*paho.Client, n)
	for i := 0; i < n; i++ {
		wg.Add(1)
		go func(i int) {
			defer wg.Done()
			cs[i] = connect5(fmt.Sprintf("bench-conn-%d", i), nil)
		}(i)
	}
	wg.Wait()
	result("conns", n, time.Since(start).Seconds(), "")
	time.Sleep(500 * time.Millisecond)
	for _, c := range cs {
		c.Disconnect(&paho.Disconnect{})
	}
}

func (v5) startup() {
	t := time.Now()
	c := connect5("bench-startup", nil)
	if _, err := c.Publish(context.Background(), &paho.Publish{Topic: "bench/first", QoS: 1, Payload: []byte("x")}); err != nil {
		panic(err)
	}
	result("startup", 1, time.Since(t).Seconds(), "")
	c.Disconnect(&paho.Disconnect{})
}
