// The workloads of bench/README.md with klauspost/compress/zstd.
package main

import (
	"bytes"
	"fmt"
	"os"
	"time"

	"github.com/klauspost/compress/zstd"
)

func best(f func() int) (float64, int) {
	least, spent, check := 1e9, 0.0, 0
	for runs := 0; runs < 3 || spent < 1.0; runs++ {
		t0 := time.Now()
		check = f()
		t := time.Since(t0).Seconds()
		if t < least {
			least = t
		}
		spent += t
	}
	return least, check
}

func must[T any](v T, err error) T {
	if err != nil {
		panic(err)
	}
	return v
}

func main() {
	dir := os.Args[1]
	levels := map[int]zstd.EncoderLevel{1: zstd.SpeedFastest, 3: zstd.SpeedDefault}
	dec := must(zstd.NewReader(nil, zstd.WithDecoderConcurrency(1)))
	for _, name := range []string{"log.txt", "rows.json", "code.txt", "nums.bin"} {
		data := must(os.ReadFile(dir + "/" + name))
		for _, level := range []int{1, 3} {
			enc := must(zstd.NewWriter(nil, zstd.WithEncoderLevel(levels[level]), zstd.WithEncoderConcurrency(1), zstd.WithEncoderCRC(false)))
			var packed []byte
			t, size := best(func() int {
				packed = enc.EncodeAll(data, packed[:0])
				return len(packed)
			})
			fmt.Printf("c%d\t%s\t%d\t%d\t%g\t%d\n", level, name, len(data), size, t, size)
		}
		frame := must(os.ReadFile(dir + "/" + name + ".zst"))
		var out []byte
		t, size := best(func() int {
			out = must(dec.DecodeAll(frame, out[:0]))
			return len(out)
		})
		fmt.Printf("d\t%s\t%d\t%d\t%g\t%d\n", name, len(frame), size, t, int(out[size/2])+int(out[size-1]))
	}
	all := must(os.ReadFile(dir + "/msgs.json"))
	msgs := bytes.SplitAfter(all, []byte("\n"))
	msgs = msgs[:len(msgs)-1]
	for _, level := range []int{1, 3} {
		enc := must(zstd.NewWriter(nil, zstd.WithEncoderLevel(levels[level]), zstd.WithEncoderConcurrency(1), zstd.WithEncoderCRC(false)))
		var frames [][]byte
		t, size := best(func() int {
			frames = frames[:0]
			total := 0
			for _, m := range msgs {
				f := enc.EncodeAll(m, nil)
				total += len(f)
				frames = append(frames, f)
			}
			return total
		})
		fmt.Printf("mc%d\tmsgs.json\t%d\t%d\t%g\t%d\n", level, len(all), size, t, len(msgs))
		if level == 3 {
			td, back := best(func() int {
				total := 0
				for _, f := range frames {
					total += len(must(dec.DecodeAll(f, nil)))
				}
				return total
			})
			fmt.Printf("md\tmsgs.json\t%d\t%d\t%g\t%d\n", size, back, td, len(msgs))
		}
	}
}
