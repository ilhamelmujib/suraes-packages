package main

import (
	"fmt"
	"sync"
	"sync/atomic"
	"time"

	mqtt "github.com/eclipse/paho.mqtt.golang"
)

type v4 struct{}

func opts(id string) *mqtt.ClientOptions {
	o := mqtt.NewClientOptions().AddBroker("tcp://" + addr()).SetClientID(id)
	o.SetKeepAlive(60 * time.Second).SetCleanSession(true).SetAutoReconnect(false)
	o.SetOrderMatters(false)
	return o
}

func connect(id string) mqtt.Client {
	c := mqtt.NewClient(opts(id))
	t := c.Connect()
	t.Wait()
	if t.Error() != nil {
		panic(t.Error())
	}
	return c
}

func (v4) publish(w string, n, size int, qos byte) {
	c := connect("bench-pub-" + w)
	data := make([]byte, size)
	for i := range data {
		data[i] = 120
	}
	toks := make([]mqtt.Token, 0, n)
	start := time.Now()
	for i := 0; i < n; i++ {
		toks = append(toks, c.Publish("bench/pub", qos, false, data))
	}
	for _, t := range toks {
		t.Wait()
	}
	result(w, n, time.Since(start).Seconds(), "")
	c.Disconnect(250)
}

func (v4) pubsub(w string, n, size int, qos byte) {
	var got int64
	done := make(chan struct{})
	sc := connect("bench-sub-" + w)
	pc := connect("bench-pub-" + w)
	t := sc.Subscribe("bench/ps", qos, func(_ mqtt.Client, m mqtt.Message) {
		if atomic.AddInt64(&got, 1) == int64(n) {
			close(done)
		}
	})
	t.Wait()
	data := make([]byte, size)
	for i := range data {
		data[i] = 120
	}
	start := time.Now()
	go func() {
		for i := 0; i < n; i++ {
			pc.Publish("bench/ps", qos, false, data)
		}
	}()
	<-done
	result(w, n, time.Since(start).Seconds(), "")
	sc.Disconnect(250)
	pc.Disconnect(250)
}

func (v4) rtt(w string, n int, qos byte) {
	ch := make(chan struct{}, 1)
	c := connect("bench-rtt-" + w)
	c.Subscribe("bench/rtt", qos, func(_ mqtt.Client, m mqtt.Message) { ch <- struct{}{} }).Wait()
	data := []byte("0123456789abcdef")
	for i := 0; i < 1000; i++ {
		c.Publish("bench/rtt", qos, false, data)
		<-ch
	}
	lat := make([]float64, 0, n)
	start := time.Now()
	for i := 0; i < n; i++ {
		t := time.Now()
		c.Publish("bench/rtt", qos, false, data)
		<-ch
		lat = append(lat, float64(time.Since(t).Nanoseconds())/1000.0)
	}
	result(w, n, time.Since(start).Seconds(), rttExtra(lat))
	c.Disconnect(250)
}

func (v4) conns(n int) {
	start := time.Now()
	var wg sync.WaitGroup
	cs := make([]mqtt.Client, n)
	for i := 0; i < n; i++ {
		wg.Add(1)
		go func(i int) {
			defer wg.Done()
			c := mqtt.NewClient(opts(fmt.Sprintf("bench-conn-%d", i)))
			t := c.Connect()
			t.Wait()
			if t.Error() == nil {
				cs[i] = c
			}
		}(i)
	}
	wg.Wait()
	for _, c := range cs {
		if c == nil {
			panic("a connection failed")
		}
	}
	result("conns", n, time.Since(start).Seconds(), "")
	time.Sleep(500 * time.Millisecond)
	for _, c := range cs {
		c.Disconnect(0)
	}
}

func (v4) startup() {
	t := time.Now()
	c := connect("bench-startup")
	c.Publish("bench/first", 1, false, []byte("x")).Wait()
	result("startup", 1, time.Since(t).Seconds(), "")
	c.Disconnect(250)
}
