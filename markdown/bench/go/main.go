// The workloads of ../README.md for goldmark with its GFM extension.
//
//	gobench <workload>
//
// Prints one line: name, renders, seconds, 0, 0, check (the bytes of the last render).
// MDBENCH_OUT=file writes the last render to that file.
package main

import (
	"bytes"
	"fmt"
	"os"
	"time"

	"github.com/yuin/goldmark"
	"github.com/yuin/goldmark/extension"
	"github.com/yuin/goldmark/renderer/html"
)

func main() {
	w := os.Args[1]
	src, err := os.ReadFile("data/" + w + ".md")
	if err != nil {
		panic(err)
	}
	md := goldmark.New(goldmark.WithExtensions(extension.GFM), goldmark.WithRendererOptions(html.WithUnsafe()))
	n := 2000
	if w == "small" {
		n = 1000000
	}
	size := 0
	last := ""
	t0 := time.Now()
	for i := 0; i < n; i++ {
		var buf bytes.Buffer
		if err := md.Convert(src, &buf); err != nil {
			panic(err)
		}
		last = buf.String()
		size = len(last)
	}
	secs := time.Since(t0).Seconds()
	if keep := os.Getenv("MDBENCH_OUT"); keep != "" {
		os.WriteFile(keep, []byte(last), 0o644)
	}
	fmt.Printf("%s\t%d\t%f\t0\t0\t%d\n", w, n, secs, size)
}
