//go:build !modernc

package main

// mattn/go-sqlite3 (cgo) linked against the system's libsqlite3 (build tag libsqlite3).
import _ "github.com/mattn/go-sqlite3"

const driverName = "sqlite3"
const flavour = "mattn/go-sqlite3 (cgo, libsqlite3)"
