// Usage: go_tool sign|verify KEYS OUT_OR_DIR   (golang-jwt v5)
package main

import (
	"crypto"
	"crypto/x509"
	"encoding/json"
	"encoding/pem"
	"fmt"
	"os"
	"path/filepath"
	"sort"
	"strings"

	"github.com/golang-jwt/jwt/v5"
)

var algs = []string{"HS256", "HS384", "HS512", "RS256", "RS384", "RS512", "PS256", "PS384", "PS512", "ES256", "ES384"}
var methods = map[string]jwt.SigningMethod{"HS256": jwt.SigningMethodHS256, "HS384": jwt.SigningMethodHS384, "HS512": jwt.SigningMethodHS512,
	"RS256": jwt.SigningMethodRS256, "RS384": jwt.SigningMethodRS384, "RS512": jwt.SigningMethodRS512,
	"PS256": jwt.SigningMethodPS256, "PS384": jwt.SigningMethodPS384, "PS512": jwt.SigningMethodPS512,
	"ES256": jwt.SigningMethodES256, "ES384": jwt.SigningMethodES384}

func must(err error) {
	if err != nil {
		panic(err)
	}
}

func pemName(a string) string {
	if a[0] == 'R' || a[0] == 'P' {
		return "rsa"
	}
	if a == "ES256" {
		return "ec256"
	}
	return "ec384"
}

func keys(dir, a string) (priv, pub any) {
	if strings.HasPrefix(a, "HS") {
		b, err := os.ReadFile(filepath.Join(dir, "hs.key"))
		must(err)
		return b, b
	}
	b, err := os.ReadFile(filepath.Join(dir, pemName(a)+".pem"))
	must(err)
	blk, _ := pem.Decode(b)
	k, err := x509.ParsePKCS8PrivateKey(blk.Bytes)
	must(err)
	return k, k.(interface{ Public() crypto.PublicKey }).Public()
}

func main() {
	mode, dir, target := os.Args[1], os.Args[2], os.Args[3]
	if mode == "sign" {
		out := map[string]string{}
		for _, a := range algs {
			priv, _ := keys(dir, a)
			t := jwt.NewWithClaims(methods[a], jwt.MapClaims{"sub": "xcheck", "iss": "x", "aud": "api", "exp": 4102444800, "n": 1})
			s, err := t.SignedString(priv)
			must(err)
			out[a] = s
		}
		b, _ := json.MarshalIndent(out, "", " ")
		must(os.WriteFile(target, b, 0o644))
		return
	}
	files, _ := filepath.Glob(filepath.Join(target, "*.json"))
	sort.Strings(files)
	for _, f := range files {
		who := strings.TrimSuffix(filepath.Base(f), ".json")
		b, _ := os.ReadFile(f)
		toks := map[string]string{}
		must(json.Unmarshal(b, &toks))
		for _, a := range algs {
			_, pub := keys(dir, a)
			_, err := jwt.Parse(toks[a], func(*jwt.Token) (any, error) { return pub, nil }, jwt.WithValidMethods([]string{a}), jwt.WithAudience("api"))
			r := "ok"
			if err != nil {
				r = "FAIL " + err.Error()
			}
			fmt.Printf("go-golang-jwt\t%s\t%s\t%s\n", who, a, r)
		}
	}
}
