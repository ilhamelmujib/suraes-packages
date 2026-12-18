// A load generator for MCP servers that speaks raw JSON-RPC, so every server gets the
// same traffic whatever SDK it is written with. One run prints one JSON line.
//
//	driver -cmd "./server" -transport stdio|http -era modern|legacy -workload add|echo|big \
//	       -mode seq|pipe -n 5000 -conc 16
package main

import (
	"bufio"
	"bytes"
	"encoding/json"
	"flag"
	"fmt"
	"io"
	"net"
	"net/http"
	"os"
	"os/exec"
	"strings"
	"sync"
	"sync/atomic"
	"syscall"
	"time"
)

const modernMeta = `"_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28","io.modelcontextprotocol/clientInfo":{"name":"driver","version":"1"},"io.modelcontextprotocol/clientCapabilities":{}}`

func callParams(workload string) (string, string) {
	switch workload {
	case "echo":
		return "echo", `{"text":"hello world"}`
	case "big":
		return "big", `{"bytes":10000}`
	}
	return "add", `{"a":2,"b":40}`
}

func callLine(id int, workload string, modern bool) string {
	name, args := callParams(workload)
	if modern {
		return fmt.Sprintf(`{"jsonrpc":"2.0","id":%d,"method":"tools/call","params":{"name":"%s","arguments":%s,%s}}`, id, name, args, modernMeta)
	}
	return fmt.Sprintf(`{"jsonrpc":"2.0","id":%d,"method":"tools/call","params":{"name":"%s","arguments":%s}}`, id, name, args)
}

type result struct {
	Server     string  `json:"server"`
	Transport  string  `json:"transport"`
	Era        string  `json:"era"`
	Workload   string  `json:"workload"`
	Mode       string  `json:"mode"`
	N          int     `json:"n"`
	Conc       int     `json:"conc"`
	Seconds    float64 `json:"seconds"`
	PerSecond  float64 `json:"per_second"`
	ColdMs     float64 `json:"cold_ms"`
	MaxRSSKB   int64   `json:"max_rss_kb"`
	Errors     int     `json:"errors"`
}

func check(ok bool, msg string) {
	if !ok {
		fmt.Fprintln(os.Stderr, "driver:", msg)
		os.Exit(2)
	}
}

func main() {
	cmdline := flag.String("cmd", "", "the server program and its arguments")
	transport := flag.String("transport", "stdio", "stdio or http")
	era := flag.String("era", "modern", "modern or legacy")
	workload := flag.String("workload", "add", "add, echo or big")
	mode := flag.String("mode", "seq", "seq or pipe (stdio window / http connections)")
	n := flag.Int("n", 5000, "calls")
	conc := flag.Int("conc", 16, "calls in flight in pipe mode")
	port := flag.Int("port", 18900, "port for http")
	label := flag.String("label", "", "name of the server in the output")
	flag.Parse()
	modern := *era == "modern"
	words := strings.Fields(*cmdline)
	args := words[1:]
	if *transport == "http" {
		args = append(args, "--http", fmt.Sprint(*port))
	}
	cmd := exec.Command(words[0], args...)
	cmd.Stderr = nil
	var stdin io.WriteCloser
	var stdout *bufio.Reader
	if *transport == "stdio" {
		stdin, _ = cmd.StdinPipe()
		o, _ := cmd.StdoutPipe()
		stdout = bufio.NewReaderSize(o, 1<<20)
	}
	start := time.Now()
	check(cmd.Start() == nil, "cannot start the server")
	res := result{Server: *label, Transport: *transport, Era: *era, Workload: *workload, Mode: *mode, N: *n, Conc: 1}
	if *mode == "pipe" {
		res.Conc = *conc
	}
	var run func()
	if *transport == "stdio" {
		run = stdioRun(stdin, stdout, modern, *workload, *mode, *n, *conc, start, &res)
	} else {
		run = httpRun(*port, modern, *workload, *mode, *n, *conc, start, &res)
	}
	run()
	// end the server and read its peak memory
	if stdin != nil {
		stdin.Close()
	}
	_ = cmd.Process.Signal(syscall.SIGTERM)
	done := make(chan struct{})
	go func() { cmd.Wait(); close(done) }()
	select {
	case <-done:
	case <-time.After(3 * time.Second):
		cmd.Process.Kill()
		<-done
	}
	if ru, ok := cmd.ProcessState.SysUsage().(*syscall.Rusage); ok {
		res.MaxRSSKB = int64(ru.Maxrss) / 1024 // bytes on macOS
		if strings.Contains(strings.ToLower(os.Getenv("GOOS_RSS")), "linux") {
			res.MaxRSSKB = int64(ru.Maxrss)
		}
	}
	res.PerSecond = float64(res.N) / res.Seconds
	b, _ := json.Marshal(res)
	fmt.Println(string(b))
}

func stdioRun(in io.WriteCloser, out *bufio.Reader, modern bool, workload, mode string, n, conc int, start time.Time, res *result) func() {
	send := func(s string) { _, err := in.Write([]byte(s + "\n")); check(err == nil, "write failed") }
	recv := func() string { l, err := out.ReadString('\n'); check(err == nil, "the server closed its output: "+fmt.Sprint(err)); return l }
	if modern {
		send(`{"jsonrpc":"2.0","id":1,"method":"server/discover","params":{` + modernMeta + `}}`)
		check(strings.Contains(recv(), `"result"`), "discover failed")
	} else {
		send(`{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-11-25","capabilities":{},"clientInfo":{"name":"driver","version":"1"}}}`)
		check(strings.Contains(recv(), `"result"`), "initialize failed")
		send(`{"jsonrpc":"2.0","method":"notifications/initialized"}`)
	}
	send(callLine(2, workload, modern))
	l := recv()
	check(strings.Contains(l, `"result"`) && !strings.Contains(l, `"isError":true`), "first call failed: "+l)
	res.ColdMs = float64(time.Since(start).Microseconds()) / 1000
	// warm up
	for i := 0; i < 200; i++ {
		send(callLine(100+i, workload, modern))
		recv()
	}
	return func() {
		t0 := time.Now()
		if mode == "seq" {
			for i := 0; i < n; i++ {
				send(callLine(1000+i, workload, modern))
				if !strings.Contains(recv(), `"result"`) {
					res.Errors++
				}
			}
		} else {
			var errs int64
			sem := make(chan struct{}, conc)
			var wg sync.WaitGroup
			wg.Add(1)
			go func() {
				defer wg.Done()
				for i := 0; i < n; i++ {
					if !strings.Contains(recv(), `"result"`) {
						atomic.AddInt64(&errs, 1)
					}
					<-sem
				}
			}()
			w := bufio.NewWriterSize(in, 1<<16)
			for i := 0; i < n; i++ {
				sem <- struct{}{}
				w.WriteString(callLine(100000+i, workload, modern) + "\n")
				if len(sem) >= cap(sem) || i == n-1 || i%8 == 7 {
					w.Flush()
				}
			}
			w.Flush()
			wg.Wait()
			res.Errors = int(errs)
		}
		res.Seconds = time.Since(t0).Seconds()
	}
}

func httpRun(port int, modern bool, workload, mode string, n, conc int, start time.Time, res *result) func() {
	url := fmt.Sprintf("http://127.0.0.1:%d/mcp", port)
	for i := 0; i < 400; i++ {
		c, err := net.DialTimeout("tcp", fmt.Sprintf("127.0.0.1:%d", port), 100*time.Millisecond)
		if err == nil {
			c.Close()
			break
		}
		time.Sleep(10 * time.Millisecond)
	}
	if mode == "seq" {
		conc = 1
	}
	client := &http.Client{Transport: &http.Transport{MaxIdleConnsPerHost: conc, MaxConnsPerHost: conc}}
	session := ""
	post := func(body string, name string) string {
		req, _ := http.NewRequest("POST", url, strings.NewReader(body))
		req.Header.Set("Content-Type", "application/json")
		req.Header.Set("Accept", "application/json, text/event-stream")
		if modern {
			req.Header.Set("MCP-Protocol-Version", "2026-07-28")
			if name != "" {
				req.Header.Set("Mcp-Method", "tools/call")
				req.Header.Set("Mcp-Name", name)
			} else {
				req.Header.Set("Mcp-Method", "server/discover")
			}
		} else if name != "init" {
			req.Header.Set("MCP-Protocol-Version", "2025-11-25")
			if session != "" {
				req.Header.Set("Mcp-Session-Id", session)
			}
		}
		resp, err := client.Do(req)
		check(err == nil, fmt.Sprint("http: ", err))
		b, _ := io.ReadAll(resp.Body)
		resp.Body.Close()
		if name == "init" {
			session = resp.Header.Get("Mcp-Session-Id")
		}
		return string(b)
	}
	toolName, _ := callParams(workload)
	if modern {
		check(strings.Contains(post(`{"jsonrpc":"2.0","id":1,"method":"server/discover","params":{`+modernMeta+`}}`, ""), `"result"`), "discover failed")
	} else {
		check(strings.Contains(post(`{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-11-25","capabilities":{},"clientInfo":{"name":"driver","version":"1"}}}`, "init"), `"result"`), "initialize failed")
		post(`{"jsonrpc":"2.0","method":"notifications/initialized"}`, "x")
	}
	first := post(callLine(2, workload, modern), toolName)
	check(strings.Contains(first, `"result"`) && !bytes.Contains([]byte(first), []byte(`"isError":true`)), "first call failed: "+first)
	res.ColdMs = float64(time.Since(start).Microseconds()) / 1000
	for i := 0; i < 200; i++ {
		post(callLine(100+i, workload, modern), toolName)
	}
	return func() {
		t0 := time.Now()
		var errs int64
		var wg sync.WaitGroup
		per := n / conc
		res.N = per * conc
		for c := 0; c < conc; c++ {
			wg.Add(1)
			go func(c int) {
				defer wg.Done()
				for i := 0; i < per; i++ {
					if !strings.Contains(post(callLine(c*1000000+i, workload, modern), toolName), `"result"`) {
						atomic.AddInt64(&errs, 1)
					}
				}
			}(c)
		}
		wg.Wait()
		res.Errors = int(errs)
		res.Seconds = time.Since(t0).Seconds()
	}
}
