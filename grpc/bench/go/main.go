// grpc-go for the benchmarks (GOMAXPROCS sets the CPUs it uses):
//
//	server ADDR              helloworld.Greeter as grpc_bench serves it
//	client ADDR CONC N SIZE  N unary calls from CONC goroutines over one connection
//	stream ADDR COUNT SIZE   one call that receives COUNT replies of SIZE bytes
//
// client and stream print one line of JSON.
package main

import (
	"context"
	"fmt"
	"io"
	"net"
	"os"
	"sort"
	"strconv"
	"strings"
	"sync"
	"time"

	"google.golang.org/grpc"
	"google.golang.org/grpc/credentials/insecure"

	pb "bench/hwpb"
)

type greeter struct {
	pb.UnimplementedGreeterServer
}

func (greeter) SayHello(_ context.Context, r *pb.HelloRequest) (*pb.HelloReply, error) {
	return &pb.HelloReply{Message: r.Name}, nil
}

// The count is the number at the start of the name.
func (greeter) SayHellos(r *pb.HelloRequest, s grpc.ServerStreamingServer[pb.HelloReply]) error {
	n, _ := strconv.Atoi(strings.SplitN(r.Name, " ", 2)[0])
	reply := &pb.HelloReply{Message: r.Name}
	for i := 0; i < n; i++ {
		if err := s.Send(reply); err != nil {
			return err
		}
	}
	return nil
}

func atoi(s string) int {
	n, err := strconv.Atoi(s)
	if err != nil {
		panic(err)
	}
	return n
}

func dial(addr string) *grpc.ClientConn {
	conn, err := grpc.NewClient(addr, grpc.WithTransportCredentials(insecure.NewCredentials()))
	if err != nil {
		panic(err)
	}
	return conn
}

func client(addr string, conc, n, size int) {
	conn := dial(addr)
	defer conn.Close()
	c := pb.NewGreeterClient(conn)
	name := strings.Repeat("x", size)
	ctx := context.Background()
	if _, err := c.SayHello(ctx, &pb.HelloRequest{Name: name}); err != nil {
		panic(err)
	}
	lat := make([][]time.Duration, conc)
	var wg sync.WaitGroup
	start := time.Now()
	for w := 0; w < conc; w++ {
		wg.Add(1)
		go func(w int) {
			defer wg.Done()
			mine := n / conc
			l := make([]time.Duration, 0, mine)
			for i := 0; i < mine; i++ {
				t0 := time.Now()
				r, err := c.SayHello(ctx, &pb.HelloRequest{Name: name})
				if err != nil || len(r.Message) != size {
					panic(fmt.Sprint("call failed: ", err))
				}
				l = append(l, time.Since(t0))
			}
			lat[w] = l
		}(w)
	}
	wg.Wait()
	secs := time.Since(start).Seconds()
	var all []time.Duration
	for _, l := range lat {
		all = append(all, l...)
	}
	sort.Slice(all, func(i, j int) bool { return all[i] < all[j] })
	us := func(p float64) float64 { return float64(all[int(p*float64(len(all)-1))].Nanoseconds()) / 1000 }
	fmt.Printf("{\"calls\": %d, \"seconds\": %.4f, \"rate\": %.0f, \"p50_us\": %.1f, \"p99_us\": %.1f}\n", len(all), secs, float64(len(all))/secs, us(0.5), us(0.99))
}

func stream(addr string, count, size int) {
	conn := dial(addr)
	defer conn.Close()
	c := pb.NewGreeterClient(conn)
	name := fmt.Sprintf("%d ", count)
	name += strings.Repeat("x", size-len(name))
	start := time.Now()
	s, err := c.SayHellos(context.Background(), &pb.HelloRequest{Name: name})
	if err != nil {
		panic(err)
	}
	got := 0
	for {
		r, err := s.Recv()
		if err == io.EOF {
			break
		}
		if err != nil || len(r.Message) != size {
			panic(fmt.Sprint("stream failed: ", err))
		}
		got++
	}
	secs := time.Since(start).Seconds()
	if got != count {
		panic("short stream")
	}
	fmt.Printf("{\"messages\": %d, \"seconds\": %.4f, \"rate\": %.0f}\n", got, secs, float64(got)/secs)
}

func main() {
	switch os.Args[1] {
	case "client":
		client(os.Args[2], atoi(os.Args[3]), atoi(os.Args[4]), atoi(os.Args[5]))
	case "stream":
		stream(os.Args[2], atoi(os.Args[3]), atoi(os.Args[4]))
	default:
		l, err := net.Listen("tcp", os.Args[2])
		if err != nil {
			panic(err)
		}
		s := grpc.NewServer()
		pb.RegisterGreeterServer(s, greeter{})
		s.Serve(l)
	}
}
