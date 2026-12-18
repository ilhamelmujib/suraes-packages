//go:build modernc

package main

// modernc.org/sqlite: SQLite translated to Go (no cgo, its own SQLite).
import _ "modernc.org/sqlite"

const driverName = "sqlite"
const flavour = "modernc.org/sqlite (pure Go)"
