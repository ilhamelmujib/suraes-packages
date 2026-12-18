// A minimal SMTP sink for the benchmarks: it takes every message and throws it away, as
// fast as it can read it, so that the server is never the slowest part. It offers
// PIPELINING, 8BITMIME, SIZE and ENHANCEDSTATUSCODES (and CHUNKING with -chunking), no TLS
// and no login. `XSTATS` answers with the counts so far, `XRESET` clears them.
//
//	go run . -addr 127.0.0.1:12525
package main

import (
	"bufio"
	"bytes"
	"flag"
	"fmt"
	"io"
	"log"
	"net"
	"strconv"
	"strings"
	"sync/atomic"
)

var (
	messages atomic.Int64
	bytesIn  atomic.Int64
	sessions atomic.Int64
	chunking = flag.Bool("chunking", false, "offer CHUNKING")
)

func main() {
	addr := flag.String("addr", "127.0.0.1:12525", "listen address")
	flag.Parse()
	l, err := net.Listen("tcp", *addr)
	if err != nil {
		log.Fatal(err)
	}
	log.Printf("sink listening on %s", l.Addr())
	for {
		c, err := l.Accept()
		if err != nil {
			log.Fatal(err)
		}
		go serve(c)
	}
}

func serve(c net.Conn) {
	defer c.Close()
	sessions.Add(1)
	r := bufio.NewReaderSize(c, 256<<10)
	w := bufio.NewWriterSize(c, 16<<10)
	reply := func(s string) {
		w.WriteString(s)
		w.WriteString("\r\n")
	}
	reply("220 sink ESMTP")
	w.Flush()
	rcpts := 0
	for {
		line, err := r.ReadString('\n')
		if err != nil {
			return
		}
		line = strings.TrimRight(line, "\r\n")
		up := strings.ToUpper(line)
		switch {
		case strings.HasPrefix(up, "EHLO"):
			ext := "250-sink\r\n250-PIPELINING\r\n250-8BITMIME\r\n250-SIZE 104857600\r\n250-ENHANCEDSTATUSCODES\r\n"
			if *chunking {
				ext += "250-CHUNKING\r\n"
			}
			w.WriteString(ext + "250 SMTPUTF8\r\n")
		case strings.HasPrefix(up, "HELO"):
			reply("250 sink")
		case strings.HasPrefix(up, "MAIL FROM:"):
			rcpts = 0
			reply("250 2.1.0 Ok")
		case strings.HasPrefix(up, "RCPT TO:"):
			rcpts++
			reply("250 2.1.5 Ok")
		case up == "DATA":
			if rcpts == 0 {
				reply("554 5.5.1 no valid recipients")
				break
			}
			reply("354 go ahead")
			w.Flush()
			n, err := readData(r)
			if err != nil {
				return
			}
			bytesIn.Add(int64(n))
			id := messages.Add(1)
			reply("250 2.0.0 Ok: queued as " + strconv.FormatInt(id, 10))
		case strings.HasPrefix(up, "BDAT "):
			f := strings.Fields(up)
			n, _ := strconv.Atoi(f[1])
			if _, err := io.CopyN(io.Discard, r, int64(n)); err != nil {
				return
			}
			bytesIn.Add(int64(n))
			id := messages.Add(1)
			reply("250 2.0.0 Ok: queued as " + strconv.FormatInt(id, 10))
		case up == "RSET":
			rcpts = 0
			reply("250 2.0.0 Ok")
		case up == "NOOP":
			reply("250 2.0.0 Ok")
		case up == "QUIT":
			reply("221 2.0.0 Bye")
			w.Flush()
			return
		case up == "XSTATS":
			reply(fmt.Sprintf("250 messages=%d bytes=%d sessions=%d", messages.Load(), bytesIn.Load(), sessions.Load()))
		case up == "XRESET":
			messages.Store(0)
			bytesIn.Store(0)
			sessions.Store(0)
			reply("250 ok")
		default:
			reply("502 5.5.1 unknown command")
		}
		// answer when the client has nothing more to say right now (pipelining)
		if r.Buffered() == 0 {
			if err := w.Flush(); err != nil {
				return
			}
		}
	}
}

var end = []byte("\r\n.\r\n")

// readData reads up to the end-of-data marker "\r\n.\r\n" without looking at lines: the
// bytes are read in large pieces and searched for the marker.
func readData(r *bufio.Reader) (int, error) {
	total := 0
	var tail []byte // the last 4 bytes seen
	// a message that is just the marker
	if p, err := r.Peek(3); err == nil && string(p) == ".\r\n" {
		r.Discard(3)
		return 0, nil
	}
	for {
		buf, err := r.Peek(1)
		if err != nil {
			return total, err
		}
		_ = buf
		n := r.Buffered()
		chunk, _ := r.Peek(n)
		var hay []byte
		if len(tail) > 0 {
			hay = append(append([]byte{}, tail...), chunk...)
		} else {
			hay = chunk
		}
		if i := bytes.Index(hay, end); i >= 0 {
			used := i + len(end) - len(tail)
			r.Discard(used)
			return total + used, nil
		}
		total += n
		r.Discard(n)
		if len(hay) >= 4 {
			tail = append(tail[:0], hay[len(hay)-4:]...)
		} else {
			tail = append(tail[:0], hay...)
		}
	}
}
