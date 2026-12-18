// go-mail and net/smtp on the workloads of bench/README.md. The first argument is the
// client (`gomail` or `netsmtp`); ONLY= picks a workload, ROUNDS= the rounds (best of).
package main

import (
	"bytes"
	"context"
	"fmt"
	"net"
	"net/smtp"
	"os"
	"strconv"
	"sync"
	"time"

	mail "github.com/wneessen/go-mail"
)

const body1k = "Halo Budi, ini adalah pesan percobaan untuk mengukur kecepatan pengiriman surel. Isinya sengaja dibuat kira-kira seribu karakter agar sama untuk setiap klien yang diukur. Baris kedua berisi kalimat yang lain lagi supaya tidak terlalu seragam, tetapi tetap hanya huruf ASCII biasa tanpa tanda baca yang aneh. Terima kasih sudah membaca sampai di sini, semoga harimu menyenangkan dan lancar dalam segala urusan. Pesan ini diulang beberapa kali. Halo Budi, ini adalah pesan percobaan untuk mengukur kecepatan pengiriman surel. Isinya sengaja dibuat kira-kira seribu karakter agar sama untuk setiap klien yang diukur. Baris kedua berisi kalimat yang lain lagi supaya tidak terlalu seragam, tetapi tetap hanya huruf ASCII biasa tanpa tanda baca yang aneh. Terima kasih sudah membaca sampai di sini, semoga harimu menyenangkan dan lancar dalam segala urusan."

func env(k, d string) string {
	if v := os.Getenv(k); v != "" {
		return v
	}
	return d
}

var addr = env("SINK", "127.0.0.1:12525")

func hostPort() (string, int) {
	h, p, _ := net.SplitHostPort(addr)
	n, _ := strconv.Atoi(p)
	return h, n
}

func want(n string) bool {
	o := os.Getenv("ONLY")
	return o == "" || o == n
}

func rounds() int {
	n, err := strconv.Atoi(env("ROUNDS", "3"))
	if err != nil {
		return 3
	}
	return n
}

func best(name string, f func()) {
	if !want(name) {
		return
	}
	b := 1e18
	for i := 0; i < rounds(); i++ {
		t := time.Now()
		f()
		d := float64(time.Since(t).Microseconds()) / 1000.0
		if d < b {
			b = d
		}
	}
	fmt.Printf("%s %.2f\n", name, b)
}

func blob(n int) []byte {
	out := make([]byte, n)
	for i := range out {
		out[i] = byte(i % 251)
	}
	return out
}

// ---------- go-mail ----------

func gmClient() *mail.Client {
	h, p := hostPort()
	c, err := mail.NewClient(h, mail.WithPort(p), mail.WithTLSPolicy(mail.NoTLS), mail.WithHELO("localhost"), mail.WithTimeout(30*time.Second))
	if err != nil {
		panic(err)
	}
	if err := c.DialWithContext(context.Background()); err != nil {
		panic(err)
	}
	return c
}

func gmSmall(i int) *mail.Msg {
	m := mail.NewMsg()
	m.From("Ani <ani@example.com>")
	m.To("Budi <budi@example.org>")
	m.Subject("Message " + strconv.Itoa(i))
	m.SetBodyString(mail.TypeTextPlain, body1k)
	return m
}

func gmRich(i int, att []byte) *mail.Msg {
	m := mail.NewMsg()
	m.From("Ani Putri <ani@example.com>")
	m.To("Budi <budi@example.org>", "Citra <citra@example.org>")
	m.Cc("dewi@example.org")
	m.Subject("Laporan bulan Desember \u2013 r\u00e9sum\u00e9 " + strconv.Itoa(i))
	text := "Halo Budi,\n\nLaporan bulan ini ada di lampiran. Caf\u00e9 \u2615 dan teh \u2013 semuanya aman.\n" + body1k
	html := "<html><body><p>Halo <b>Budi</b>,</p><p>Laporan bulan ini ada di lampiran. Caf\u00e9 \u2615 dan teh \u2013 semuanya aman.</p><p>" + body1k + "</p></body></html>"
	m.SetBodyString(mail.TypeTextPlain, text)
	m.AddAlternativeString(mail.TypeTextHTML, html)
	m.AttachReader("laporan.pdf", bytes.NewReader(att))
	return m
}

func gomail() {
	att := blob(10000)
	if want("startup") {
		t := time.Now()
		c := gmClient()
		if err := c.Send(gmSmall(0)); err != nil {
			panic(err)
		}
		c.Close()
		fmt.Printf("startup %.2f\n", float64(time.Since(t).Microseconds())/1000.0)
	}
	best("seq_small_5000", func() {
		c := gmClient()
		for i := 0; i < 5000; i++ {
			if err := c.Send(gmSmall(i)); err != nil {
				panic(err)
			}
		}
		c.Close()
	})
	best("seq_rich_2000", func() {
		c := gmClient()
		for i := 0; i < 2000; i++ {
			if err := c.Send(gmRich(i, att)); err != nil {
				panic(err)
			}
		}
		c.Close()
	})
	best("pool_small_c16_20000", func() {
		pool := make(chan *mail.Client, 8)
		for i := 0; i < 8; i++ {
			pool <- gmClient()
		}
		var wg sync.WaitGroup
		for w := 0; w < 16; w++ {
			wg.Add(1)
			go func(w int) {
				defer wg.Done()
				for i := 0; i < 1250; i++ {
					c := <-pool
					if err := c.Send(gmSmall(w*1250 + i)); err != nil {
						panic(err)
					}
					pool <- c
				}
			}(w)
		}
		wg.Wait()
		for i := 0; i < 8; i++ {
			(<-pool).Close()
		}
	})
	var big []byte
	if want("large_10mb") {
		big = blob(10000000)
	}
	best("large_10mb", func() {
		c := gmClient()
		m := mail.NewMsg()
		m.From("ani@example.com")
		m.To("budi@example.org")
		m.Subject("10 MB")
		m.SetBodyString(mail.TypeTextPlain, "attached")
		m.AttachReader("big.bin", bytes.NewReader(big))
		if err := c.Send(m); err != nil {
			panic(err)
		}
		c.Close()
	})
	best("build_small_100k", func() {
		n := 0
		for i := 0; i < 100000; i++ {
			m := gmSmall(i)
			n += writeLen(m)
		}
		if n == 0 {
			fmt.Println("empty")
		}
	})
	best("build_rich_20k", func() {
		n := 0
		for i := 0; i < 20000; i++ {
			m := gmRich(i, att)
			n += writeLen(m)
		}
		if n == 0 {
			fmt.Println("empty")
		}
	})
}

type counter struct{ n int }

func (c *counter) Write(p []byte) (int, error) { c.n += len(p); return len(p), nil }

func writeLen(m *mail.Msg) int {
	c := &counter{}
	if _, err := m.WriteTo(c); err != nil {
		panic(err)
	}
	return c.n
}

// ---------- net/smtp (the message is written by hand) ----------

func nsSend(c *smtp.Client, from, to string, data []byte) {
	if err := c.Mail(from); err != nil {
		panic(err)
	}
	if err := c.Rcpt(to); err != nil {
		panic(err)
	}
	w, err := c.Data()
	if err != nil {
		panic(err)
	}
	if _, err := w.Write(data); err != nil {
		panic(err)
	}
	if err := w.Close(); err != nil {
		panic(err)
	}
}

func nsSmall(i int) []byte {
	return []byte("From: Ani <ani@example.com>\r\nTo: Budi <budi@example.org>\r\nSubject: Message " + strconv.Itoa(i) +
		"\r\nDate: Fri, 19 Dec 2026 01:00:00 +0000\r\nMessage-ID: <" + strconv.Itoa(i) + "@example.com>\r\nMIME-Version: 1.0\r\nContent-Type: text/plain; charset=UTF-8\r\n\r\n" + body1k + "\r\n")
}

func nsClient() *smtp.Client {
	c, err := smtp.Dial(addr)
	if err != nil {
		panic(err)
	}
	if err := c.Hello("localhost"); err != nil {
		panic(err)
	}
	return c
}

func netsmtp() {
	if want("startup") {
		t := time.Now()
		c := nsClient()
		nsSend(c, "ani@example.com", "budi@example.org", nsSmall(0))
		c.Quit()
		fmt.Printf("startup %.2f\n", float64(time.Since(t).Microseconds())/1000.0)
	}
	best("seq_small_5000", func() {
		c := nsClient()
		for i := 0; i < 5000; i++ {
			nsSend(c, "ani@example.com", "budi@example.org", nsSmall(i))
		}
		c.Quit()
	})
	best("pool_small_c16_20000", func() {
		pool := make(chan *smtp.Client, 8)
		for i := 0; i < 8; i++ {
			pool <- nsClient()
		}
		var wg sync.WaitGroup
		for w := 0; w < 16; w++ {
			wg.Add(1)
			go func(w int) {
				defer wg.Done()
				for i := 0; i < 1250; i++ {
					c := <-pool
					nsSend(c, "ani@example.com", "budi@example.org", nsSmall(w*1250+i))
					pool <- c
				}
			}(w)
		}
		wg.Wait()
		for i := 0; i < 8; i++ {
			(<-pool).Quit()
		}
	})
}

func main() {
	if len(os.Args) < 2 {
		fmt.Fprintln(os.Stderr, "usage: smtpbench gomail|netsmtp")
		os.Exit(2)
	}
	switch os.Args[1] {
	case "gomail":
		gomail()
	case "netsmtp":
		netsmtp()
	}
}
