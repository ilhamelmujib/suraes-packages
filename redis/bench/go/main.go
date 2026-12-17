// go-redis v9 on the workloads of bench/README.md.
package main

import (
	"context"
	"fmt"
	"math"
	"os"
	"strings"
	"time"

	"github.com/redis/go-redis/v9"
)

func best(name string, body func() error) {
	fastest := math.Inf(1)
	for r := 0; r < 5; r++ {
		t := time.Now()
		if err := body(); err != nil {
			fmt.Fprintln(os.Stderr, name, err)
			os.Exit(1)
		}
		fastest = math.Min(fastest, time.Since(t).Seconds())
	}
	fmt.Printf("%s %.1f\n", name, fastest*1000)
}

func main() {
	ctx := context.Background()
	addr := os.Getenv("REDIS_ADDR")
	if addr == "" {
		addr = "127.0.0.1:6379"
	}
	db := redis.NewClient(&redis.Options{Addr: addr, PoolSize: 1, Protocol: 2})
	db.FlushDB(ctx)
	value := "0123456789abcdef"
	v32 := value + value
	keys := make([]string, 1000)
	pairs := []interface{}{}
	for i := range keys {
		keys[i] = fmt.Sprintf("m%d", i)
		pairs = append(pairs, keys[i], v32)
	}
	db.MSet(ctx, pairs...)
	db.Set(ctx, "big", strings.Repeat("x", 1048576), 0)
	h := []interface{}{}
	for i := 0; i < 100; i++ {
		h = append(h, fmt.Sprintf("f%d", i), fmt.Sprintf("value %d", i))
	}
	db.HSet(ctx, "h", h...)
	l := []interface{}{}
	for i := 0; i < 1000; i++ {
		l = append(l, fmt.Sprintf("item %d", i))
	}
	db.RPush(ctx, "l", l...)

	best("set", func() error {
		for i := 0; i < 20000; i++ {
			if err := db.Set(ctx, fmt.Sprintf("k%d", i%100), value, 0).Err(); err != nil {
				return err
			}
		}
		return nil
	})
	best("get", func() error {
		for i := 0; i < 20000; i++ {
			if _, err := db.Get(ctx, fmt.Sprintf("k%d", i%100)).Result(); err != nil {
				return err
			}
		}
		return nil
	})
	best("mget", func() error {
		for i := 0; i < 200; i++ {
			vs, err := db.MGet(ctx, keys...).Result()
			if err != nil || len(vs) != 1000 {
				return fmt.Errorf("mget %v", err)
			}
		}
		return nil
	})
	best("pipeline", func() error {
		for r := 0; r < 10; r++ {
			p := db.Pipeline()
			cmds := make([]*redis.IntCmd, 10000)
			for i := range cmds {
				cmds[i] = p.Incr(ctx, "counter")
			}
			if _, err := p.Exec(ctx); err != nil {
				return err
			}
		}
		return nil
	})
	best("big", func() error {
		for i := 0; i < 200; i++ {
			b, err := db.Get(ctx, "big").Bytes()
			if err != nil || len(b) != 1048576 {
				return fmt.Errorf("big %v", err)
			}
		}
		return nil
	})
	best("hgetall", func() error {
		for i := 0; i < 2000; i++ {
			m, err := db.HGetAll(ctx, "h").Result()
			if err != nil || len(m) != 100 {
				return fmt.Errorf("hgetall %v", err)
			}
		}
		return nil
	})
	best("lrange", func() error {
		for i := 0; i < 1000; i++ {
			vs, err := db.LRange(ctx, "l", 0, -1).Result()
			if err != nil || len(vs) != 1000 {
				return fmt.Errorf("lrange %v", err)
			}
		}
		return nil
	})
}
