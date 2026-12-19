// The other side of the interop tests: grpc-go serving tests/protos/echo.proto as
// the suraes tests expect it (`server ADDR`), or calling a suraes server and checking
// every kind of call (`client ADDR`).
package main

import (
	"context"
	"crypto/ecdsa"
	"crypto/elliptic"
	"crypto/rand"
	"crypto/tls"
	"crypto/x509"
	"crypto/x509/pkix"
	"encoding/pem"
	"errors"
	"math/big"
	"fmt"
	"io"
	"net"
	"os"
	"strings"
	"time"

	"google.golang.org/grpc"
	"google.golang.org/grpc/codes"
	"google.golang.org/grpc/credentials"
	"google.golang.org/grpc/credentials/insecure"
	_ "google.golang.org/grpc/encoding/gzip"
	"google.golang.org/grpc/metadata"
	"google.golang.org/grpc/status"

	pb "interop/echopb"
)

type echo struct {
	pb.UnimplementedEchoServer
}

func (echo) Say(ctx context.Context, r *pb.Req) (*pb.Res, error) {
	if r.Fail != 0 {
		return nil, status.Errorf(codes.Code(r.Fail), "asked to fail: %s ✓ 100%%", r.Text)
	}
	if r.Sleep > 0 {
		select {
		case <-time.After(time.Duration(r.Sleep * float64(time.Second))):
		case <-ctx.Done():
			return nil, ctx.Err()
		}
	}
	who := ""
	if md, ok := metadata.FromIncomingContext(ctx); ok {
		if v := md.Get("x-who"); len(v) > 0 {
			who = v[0]
		}
	}
	return &pb.Res{Text: r.Text + who, Index: r.Count}, nil
}

func (echo) Repeat(r *pb.Req, s grpc.ServerStreamingServer[pb.Res]) error {
	for i := int32(0); i < r.Count; i++ {
		if err := s.Send(&pb.Res{Text: r.Text, Index: i}); err != nil {
			return err
		}
	}
	if r.Fail != 0 {
		return status.Errorf(codes.Code(r.Fail), "after %d", r.Count)
	}
	return nil
}

func (echo) Join(s grpc.ClientStreamingServer[pb.Req, pb.Res]) error {
	all := ""
	n := int32(0)
	for {
		r, err := s.Recv()
		if err == io.EOF {
			return s.SendAndClose(&pb.Res{Text: all, Index: n})
		}
		if err != nil {
			return err
		}
		all += r.Text
		n++
	}
}

func (echo) Chat(s grpc.BidiStreamingServer[pb.Req, pb.Res]) error {
	i := int32(0)
	for {
		r, err := s.Recv()
		if err == io.EOF {
			return nil
		}
		if err != nil {
			return err
		}
		if err := s.Send(&pb.Res{Text: strings.ToUpper(r.Text), Index: i}); err != nil {
			return err
		}
		i++
	}
}

func check(ok bool, what string) {
	if !ok {
		fmt.Println("FAIL:", what)
		os.Exit(1)
	}
}

func client(addr string) {
	conn, err := grpc.NewClient(addr, grpc.WithTransportCredentials(insecure.NewCredentials()))
	check(err == nil, "connect")
	defer conn.Close()
	c := pb.NewEchoClient(conn)
	ctx := context.Background()

	r, err := c.Say(ctx, &pb.Req{Text: "hi", Count: 7})
	check(err == nil && r.Text == "hi" && r.Index == 7, fmt.Sprint("unary: ", r, err))
	md := metadata.AppendToOutgoingContext(ctx, "x-who", " there")
	r, err = c.Say(md, &pb.Req{Text: "hi"})
	check(err == nil && r.Text == "hi there", fmt.Sprint("metadata: ", r, err))
	big := strings.Repeat("x", 200000)
	r, err = c.Say(ctx, &pb.Req{Text: big})
	check(err == nil && r.Text == big, "a big message")
	r, err = c.Say(ctx, &pb.Req{Text: big}, grpc.UseCompressor("gzip"))
	check(err == nil && r.Text == big, fmt.Sprint("gzip: ", err))

	_, err = c.Say(ctx, &pb.Req{Text: "no", Fail: int32(codes.NotFound)})
	st, _ := status.FromError(err)
	check(st.Code() == codes.NotFound && st.Message() == "asked to fail: no ✓ 100%", fmt.Sprint("status: ", err))
	err = conn.Invoke(ctx, "/echo.Echo/Nope", &pb.Req{}, &pb.Res{})
	check(status.Code(err) == codes.Unimplemented, fmt.Sprint("unknown method: ", err))

	short, cancel := context.WithTimeout(ctx, 50*time.Millisecond)
	_, err = c.Say(short, &pb.Req{Sleep: 0.5})
	cancel()
	check(status.Code(err) == codes.DeadlineExceeded, fmt.Sprint("deadline: ", err))

	rs, err := c.Repeat(ctx, &pb.Req{Text: "r", Count: 5})
	check(err == nil, "repeat")
	n := 0
	for {
		m, err := rs.Recv()
		if errors.Is(err, io.EOF) {
			break
		}
		check(err == nil && m.Index == int32(n), fmt.Sprint("repeat: ", err))
		n++
	}
	check(n == 5, "repeat count")
	rs, _ = c.Repeat(ctx, &pb.Req{Text: "r", Count: 2, Fail: int32(codes.Canceled)})
	_, e1 := rs.Recv()
	_, e2 := rs.Recv()
	_, e3 := rs.Recv()
	check(e1 == nil && e2 == nil && status.Code(e3) == codes.Canceled, fmt.Sprint("stream status: ", e3))
	rs, _ = c.Repeat(ctx, &pb.Req{Text: strings.Repeat("y", 1000), Count: 20000})
	n = 0
	for {
		_, err := rs.Recv()
		if err != nil {
			check(errors.Is(err, io.EOF), fmt.Sprint("many: ", err))
			break
		}
		n++
	}
	check(n == 20000, "many count")

	js, _ := c.Join(ctx)
	for _, w := range []string{"a", "b", "c"} {
		check(js.Send(&pb.Req{Text: w}) == nil, "join send")
	}
	j, err := js.CloseAndRecv()
	check(err == nil && j.Text == "abc" && j.Index == 3, fmt.Sprint("join: ", j, err))

	ch, _ := c.Chat(ctx)
	for _, w := range []string{"x", "y"} {
		check(ch.Send(&pb.Req{Text: w}) == nil, "chat send")
		m, err := ch.Recv()
		check(err == nil && m.Text == strings.ToUpper(w), fmt.Sprint("chat: ", err))
	}
	ch.CloseSend()
	_, err = ch.Recv()
	check(errors.Is(err, io.EOF), fmt.Sprint("chat end: ", err))

	done := make(chan int)
	for t := 0; t < 8; t++ {
		go func(t int) {
			good := 0
			for i := 0; i < 200; i++ {
				r, err := c.Say(ctx, &pb.Req{Text: fmt.Sprint("t", t), Count: int32(i)})
				if err == nil && r.Index == int32(i) {
					good++
				}
			}
			done <- good
		}(t)
	}
	total := 0
	for t := 0; t < 8; t++ {
		total += <-done
	}
	check(total == 1600, fmt.Sprint("concurrent: ", total))
	fmt.Println("ok: grpc-go client against", addr)
}

// A self-signed certificate for localhost and 127.0.0.1; its PEM goes to `pemPath`.
func selfSigned(pemPath string) tls.Certificate {
	key, _ := ecdsa.GenerateKey(elliptic.P256(), rand.Reader)
	tmpl := x509.Certificate{
		SerialNumber:          big.NewInt(1),
		Subject:               pkix.Name{CommonName: "localhost"},
		DNSNames:              []string{"localhost"},
		IPAddresses:           []net.IP{net.ParseIP("127.0.0.1")},
		NotBefore:             time.Now().Add(-time.Hour),
		NotAfter:              time.Now().Add(24 * time.Hour),
		KeyUsage:              x509.KeyUsageDigitalSignature | x509.KeyUsageCertSign,
		ExtKeyUsage:           []x509.ExtKeyUsage{x509.ExtKeyUsageServerAuth},
		BasicConstraintsValid: true,
		IsCA:                  true,
	}
	der, err := x509.CreateCertificate(rand.Reader, &tmpl, &tmpl, &key.PublicKey, key)
	if err != nil {
		panic(err)
	}
	pemBytes := pem.EncodeToMemory(&pem.Block{Type: "CERTIFICATE", Bytes: der})
	if err := os.WriteFile(pemPath, pemBytes, 0o644); err != nil {
		panic(err)
	}
	return tls.Certificate{Certificate: [][]byte{der}, PrivateKey: key}
}

func main() {
	if len(os.Args) < 3 {
		fmt.Println("usage: interop server|client ADDR, or interop tls-server ADDR CERT.pem")
		os.Exit(2)
	}
	if os.Args[1] == "client" {
		client(os.Args[2])
		return
	}
	l, err := net.Listen("tcp", os.Args[2])
	if err != nil {
		fmt.Println(err)
		os.Exit(1)
	}
	var opts []grpc.ServerOption
	if os.Args[1] == "tls-server" {
		cert := selfSigned(os.Args[3])
		opts = append(opts, grpc.Creds(credentials.NewTLS(&tls.Config{Certificates: []tls.Certificate{cert}})))
	}
	s := grpc.NewServer(opts...)
	pb.RegisterEchoServer(s, echo{})
	fmt.Println("listening", l.Addr())
	s.Serve(l)
}
