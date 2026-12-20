// ID token validation with a cached key set: coreos/go-oidc, the reference for Go.
// Prints "alg threads ops_per_second" lines. The key set is served by a local HTTP
// server and fetched once (RemoteKeySet caches it); the loop then only validates.
package main

import (
	"context"
	"crypto"
	"crypto/ecdsa"
	"crypto/elliptic"
	"crypto/rand"
	"crypto/rsa"
	"encoding/json"
	"fmt"
	"net/http"
	"net/http/httptest"
	"sync"
	"sync/atomic"
	"time"

	"github.com/coreos/go-oidc/v3/oidc"
	"github.com/go-jose/go-jose/v4"
	"github.com/go-jose/go-jose/v4/jwt"
)

func run(name string, key any, alg jose.SignatureAlgorithm, kid string) {
	pub := jose.JSONWebKey{Key: key.(crypto.Signer).Public(), KeyID: kid, Algorithm: string(alg), Use: "sig"}
	set := jose.JSONWebKeySet{Keys: []jose.JSONWebKey{pub}}
	srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		json.NewEncoder(w).Encode(set)
	}))
	defer srv.Close()
	issuer := "https://idp.example"
	signer, _ := jose.NewSigner(jose.SigningKey{Algorithm: alg, Key: jose.JSONWebKey{Key: key, KeyID: kid}}, (&jose.SignerOptions{}).WithType("JWT"))
	now := time.Now()
	claims := map[string]any{"iss": issuer, "sub": "user-42", "aud": "app", "exp": now.Add(time.Hour).Unix(), "iat": now.Unix(), "nonce": "n-0S6_WzA2Mj", "email": "ani@example.com"}
	raw, err := jwt.Signed(signer).Claims(claims).Serialize()
	if err != nil {
		panic(err)
	}
	ctx := context.Background()
	keys := oidc.NewRemoteKeySet(ctx, srv.URL)
	verifier := oidc.NewVerifier(issuer, keys, &oidc.Config{ClientID: "app", SupportedSigningAlgs: []string{string(alg)}})
	check := func() {
		t, err := verifier.Verify(ctx, raw)
		if err != nil {
			panic(err)
		}
		if t.Nonce != "n-0S6_WzA2Mj" {
			panic("nonce")
		}
	}
	check()
	for _, threads := range []int{1, 4} {
		best := 0.0
		for round := 0; round < 3; round++ {
			var n int64
			stop := time.Now().Add(2 * time.Second)
			var wg sync.WaitGroup
			start := time.Now()
			for i := 0; i < threads; i++ {
				wg.Add(1)
				go func() {
					defer wg.Done()
					var local int64
					for time.Now().Before(stop) {
						for j := 0; j < 50; j++ {
							check()
						}
						local += 50
					}
					atomic.AddInt64(&n, local)
				}()
			}
			wg.Wait()
			ops := float64(n) / time.Since(start).Seconds()
			if ops > best {
				best = ops
			}
		}
		fmt.Printf("%s %d %.0f\n", name, threads, best)
	}
}

func main() {
	ec, _ := ecdsa.GenerateKey(elliptic.P256(), rand.Reader)
	run("ES256", ec, jose.ES256, "k1")
	rk, _ := rsa.GenerateKey(rand.Reader, 2048)
	run("RS256", rk, jose.RS256, "k1")
}
