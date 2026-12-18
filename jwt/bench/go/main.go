// golang-jwt/jwt v5 on the workloads of bench/README.md: `gobench <workload>`.
package main

import (
	"crypto"
	"crypto/ecdsa"
	"crypto/elliptic"
	"crypto/rsa"
	"crypto/x509"
	"encoding/base64"
	"encoding/json"
	"encoding/pem"
	"fmt"
	"math/big"
	"os"
	"strconv"
	"strings"
	"time"

	"github.com/golang-jwt/jwt/v5"
)

type Claims struct {
	Sub   string `json:"sub"`
	Iss   string `json:"iss"`
	Aud   string `json:"aud"`
	Exp   int64  `json:"exp"`
	Iat   int64  `json:"iat"`
	Role  string `json:"role"`
	Admin bool   `json:"admin"`
}

func (c Claims) GetExpirationTime() (*jwt.NumericDate, error) {
	return jwt.NewNumericDate(time.Unix(c.Exp, 0)), nil
}
func (c Claims) GetIssuedAt() (*jwt.NumericDate, error) {
	return jwt.NewNumericDate(time.Unix(c.Iat, 0)), nil
}
func (c Claims) GetNotBefore() (*jwt.NumericDate, error) { return nil, nil }
func (c Claims) GetIssuer() (string, error)              { return c.Iss, nil }
func (c Claims) GetSubject() (string, error)             { return c.Sub, nil }
func (c Claims) GetAudience() (jwt.ClaimStrings, error)  { return jwt.ClaimStrings{c.Aud}, nil }

func must(err error) {
	if err != nil {
		panic(err)
	}
}

func keyDir() string {
	if d := os.Getenv("BENCH_KEYS"); d != "" {
		return d
	}
	return "../keys"
}

func loadPEM(name string) any {
	b, err := os.ReadFile(keyDir() + "/" + name + ".pem")
	must(err)
	blk, _ := pem.Decode(b)
	k, err := x509.ParsePKCS8PrivateKey(blk.Bytes)
	must(err)
	return k
}

func setup(prefix string) (sign any, verify any, m jwt.SigningMethod) {
	switch prefix {
	case "hs256":
		k := []byte("0123456789abcdef0123456789abcdef")
		return k, k, jwt.SigningMethodHS256
	case "rs256":
		k := loadPEM("rsa").(*rsa.PrivateKey)
		return k, &k.PublicKey, jwt.SigningMethodRS256
	case "ps256":
		k := loadPEM("rsa").(*rsa.PrivateKey)
		return k, &k.PublicKey, jwt.SigningMethodPS256
	case "es256":
		k := loadPEM("ec256").(*ecdsa.PrivateKey)
		return k, &k.PublicKey, jwt.SigningMethodES256
	}
	panic("unknown algorithm " + prefix)
}

func emit(name string, ops int, d time.Duration) {
	fmt.Printf("%s\t%d\t%.6f\n", name, ops, d.Seconds())
}

func claims() Claims {
	now := time.Now().Unix()
	return Claims{Sub: "user-1234", Iss: "https://auth.example.com", Aud: "api", Exp: now + 3600, Iat: now, Role: "editor", Admin: false}
}

func b64u(s string) []byte {
	b, err := base64.RawURLEncoding.DecodeString(s)
	must(err)
	return b
}

type jwk struct {
	Kty string `json:"kty"`
	Kid string `json:"kid"`
	N   string `json:"n"`
	E   string `json:"e"`
	Crv string `json:"crv"`
	X   string `json:"x"`
	Y   string `json:"y"`
}

func parseJWKS(data []byte) int {
	var set struct {
		Keys []jwk `json:"keys"`
	}
	must(json.Unmarshal(data, &set))
	n := 0
	for _, k := range set.Keys {
		switch k.Kty {
		case "RSA":
			pk := &rsa.PublicKey{N: new(big.Int).SetBytes(b64u(k.N)), E: int(new(big.Int).SetBytes(b64u(k.E)).Int64())}
			if pk.N.BitLen() < 2048 {
				panic("short key")
			}
			_ = crypto.PublicKey(pk)
			n++
		case "EC":
			x, y := new(big.Int).SetBytes(b64u(k.X)), new(big.Int).SetBytes(b64u(k.Y))
			c := elliptic.P256()
			if k.Crv == "P-384" {
				c = elliptic.P384()
			}
			// validate the point as a library that checks keys does (ecdsa.PublicKey.ECDH validates)
			pk := &ecdsa.PublicKey{Curve: c, X: x, Y: y}
			if _, err := pk.ECDH(); err != nil {
				panic(err)
			}
			n++
		}
	}
	return n
}

func main() {
	w := "hs256_sign"
	if len(os.Args) > 1 {
		w = os.Args[1]
	}
	n := 1000
	if s := os.Getenv("BENCH_N"); s != "" {
		n, _ = strconv.Atoi(s)
	}
	if w == "startup" {
		k := []byte("0123456789abcdef0123456789abcdef")
		c := claims()
		tok, err := jwt.NewWithClaims(jwt.SigningMethodHS256, c).SignedString(k)
		must(err)
		var out Claims
		_, err = jwt.ParseWithClaims(tok, &out, func(*jwt.Token) (any, error) { return k, nil }, jwt.WithValidMethods([]string{"HS256"}))
		must(err)
		fmt.Printf("startup\t1\t%d\n", len(out.Sub))
		return
	}
	if w == "jwks" {
		data, err := os.ReadFile(keyDir() + "/jwks.json")
		must(err)
		total := 0
		t0 := time.Now()
		for i := 0; i < n; i++ {
			total += parseJWKS(data)
		}
		d := time.Since(t0)
		if total != n*6 {
			panic("expected 6 keys per set")
		}
		emit("jwks", n, d)
		return
	}
	parts := strings.Split(w, "_")
	signKey, verifyKey, m := setup(parts[0])
	c := claims()
	warm := n / 10
	if warm > 100 {
		warm = 100
	}
	if parts[1] == "sign" {
		for i := 0; i < warm; i++ {
			_, err := jwt.NewWithClaims(m, c).SignedString(signKey)
			must(err)
		}
		t0 := time.Now()
		l := 0
		for i := 0; i < n; i++ {
			s, err := jwt.NewWithClaims(m, c).SignedString(signKey)
			must(err)
			l += len(s)
		}
		emit(w, n, time.Since(t0))
		if l == 0 {
			panic("no output")
		}
		return
	}
	token, err := jwt.NewWithClaims(m, c).SignedString(signKey)
	must(err)
	opts := []jwt.ParserOption{jwt.WithValidMethods([]string{m.Alg()}), jwt.WithAudience("api")}
	if parts[1] == "decode" {
		opts = append(opts, jwt.WithIssuer("https://auth.example.com"), jwt.WithSubject("user-1234"), jwt.WithLeeway(5*time.Second), jwt.WithExpirationRequired())
	}
	p := jwt.NewParser(opts...)
	one := func() int64 {
		var out Claims
		_, err := p.ParseWithClaims(token, &out, func(*jwt.Token) (any, error) { return verifyKey, nil })
		must(err)
		return out.Exp
	}
	for i := 0; i < warm; i++ {
		one()
	}
	t0 := time.Now()
	var sum int64
	for i := 0; i < n; i++ {
		sum += one()
	}
	emit(w, n, time.Since(t0))
	if sum == 0 {
		panic("no claims")
	}
}
