// The mongo-go-driver (v2) on the workloads of bench/README.md.
package main

import (
	"context"
	"fmt"
	"os"
	"sort"
	"sync"
	"time"

	"go.mongodb.org/mongo-driver/v2/bson"
	"go.mongodb.org/mongo-driver/v2/mongo"
	"go.mongodb.org/mongo-driver/v2/mongo/options"
)

type Address struct {
	City string `bson:"city"`
	Zip  string `bson:"zip"`
}

type Flat struct {
	Name   string  `bson:"name"`
	Age    int32   `bson:"age"`
	Email  string  `bson:"email"`
	Active bool    `bson:"active"`
	Score  float64 `bson:"score"`
}

type User struct {
	ID      bson.ObjectID `bson:"_id"`
	Name    string        `bson:"name"`
	Age     int32         `bson:"age"`
	Email   string        `bson:"email"`
	Active  bool          `bson:"active"`
	Score   float64       `bson:"score"`
	Tags    []string      `bson:"tags"`
	Address Address       `bson:"address"`
}

func doc(i int) bson.D {
	return bson.D{
		{Key: "name", Value: fmt.Sprintf("user-%d", i)},
		{Key: "age", Value: int32(i % 90)},
		{Key: "email", Value: fmt.Sprintf("user%d@example.com", i)},
		{Key: "active", Value: i%2 == 0},
		{Key: "score", Value: float64(i) * 0.5},
		{Key: "tags", Value: bson.A{"a", "b", "c"}},
		{Key: "address", Value: bson.D{{Key: "city", Value: "Jakarta"}, {Key: "zip", Value: "12345"}}},
	}
}

var runs = 5

var only = os.Getenv("ONLY")

func want(n string) bool { return only == "" || only == n }

func needSeed() bool {
	return only == "" || only == "seed" || only == "find_one_by_id_c1_3000" || only == "find_10k_struct" || only == "find_10k_flat" || only == "find_10k_doc"
}

func best(name string, f func()) {
	if !want(name) {
		return
	}
	b := time.Duration(1 << 62)
	for r := 0; r < runs; r++ {
		t := time.Now()
		f()
		if d := time.Since(t); d < b {
			b = d
		}
	}
	fmt.Printf("%s %.2f\n", name, float64(b.Microseconds())/1000.0)
}

func must(err error) {
	if err != nil {
		panic(err)
	}
}

func main() {
	ctx := context.Background()
	url := os.Getenv("MONGO_URL")
	t0 := time.Now()
	client, err := mongo.Connect(options.Client().ApplyURI(url))
	must(err)
	must(client.Ping(ctx, nil))
	fmt.Printf("startup %.2f\n", float64(time.Since(t0).Microseconds())/1000.0)
	if only == "startup_noauth" {
		// a login-free connection: what the time without SCRAM is
		t1 := time.Now()
		c2, err := mongo.Connect(options.Client().ApplyURI(os.Getenv("MONGO_URL_NOAUTH")))
		must(err)
		must(c2.Ping(ctx, nil))
		fmt.Printf("startup_noauth %.2f\n", float64(time.Since(t1).Microseconds())/1000.0)
		return
	}
	if only == "startup" || only == "startup_noauth" {
		return
	}
	db := client.Database("bench_go")
	must(db.Drop(ctx))
	col := db.Collection("c")

	// microbenchmarks: BSON without a server
	d := doc(7)
	raw, err := bson.Marshal(d)
	must(err)
	best("bson_encode_100k", func() {
		for i := 0; i < 100000; i++ {
			_, err := bson.Marshal(d)
			must(err)
		}
	})
	best("bson_decode_100k", func() {
		for i := 0; i < 100000; i++ {
			var out bson.D
			must(bson.Unmarshal(raw, &out))
		}
	})
	best("bson_decode_struct_100k", func() {
		for i := 0; i < 100000; i++ {
			var out User
			raw2, _ := bson.Marshal(bson.D{{Key: "_id", Value: bson.NewObjectID()}, {Key: "name", Value: "x"}})
			_ = raw2
			must(bson.Unmarshal(raw, &out))
		}
	})

	best("insert_one_c1_2000", func() {
		for i := 0; i < 2000; i++ {
			_, err := col.InsertOne(ctx, doc(i))
			must(err)
		}
	})
	best("insert_one_c32_6400", func() {
		var wg sync.WaitGroup
		for t := 0; t < 32; t++ {
			wg.Add(1)
			go func(t int) {
				defer wg.Done()
				for i := 0; i < 200; i++ {
					_, err := col.InsertOne(ctx, doc(t*200+i))
					must(err)
				}
			}(t)
		}
		wg.Wait()
	})
	must(col.Drop(ctx))
	docs := make([]any, 10000)
	if want("insert_many_10k") {
		for i := range docs {
			docs[i] = doc(i)
		}
	}
	best("insert_many_10k", func() {
		_, err := col.InsertMany(ctx, docs)
		must(err)
		must(col.Drop(ctx))
	})
	// 10k documents for the reads
	var ids []any
	if needSeed() {
		for i := range docs {
			docs[i] = doc(i)
		}
		res, err := col.InsertMany(ctx, docs)
		must(err)
		ids = res.InsertedIDs
	}
	best("find_one_by_id_c1_3000", func() {
		for i := 0; i < 3000; i++ {
			var u User
			must(col.FindOne(ctx, bson.D{{Key: "_id", Value: ids[(i*7)%len(ids)]}}).Decode(&u))
		}
	})
	best("find_10k_struct", func() {
		cur, err := col.Find(ctx, bson.D{})
		must(err)
		var out []User
		must(cur.All(ctx, &out))
		if len(out) != 10000 {
			panic("count")
		}
	})
	best("find_10k_flat", func() {
		cur, err := col.Find(ctx, bson.D{})
		must(err)
		var out []Flat
		must(cur.All(ctx, &out))
		if len(out) != 10000 {
			panic("count")
		}
	})
	best("find_10k_doc", func() {
		cur, err := col.Find(ctx, bson.D{})
		must(err)
		var out []bson.D
		must(cur.All(ctx, &out))
		if len(out) != 10000 {
			panic("count")
		}
	})
	_ = sort.Ints
	must(db.Drop(ctx))
	must(client.Disconnect(ctx))
}
