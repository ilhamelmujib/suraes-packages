// The template workloads of ../README.md for templ and html/template.
//
//	gobench <templ|html/template> <workload>
//
// Prints one line: name, renders, seconds, 0, 0, check (the bytes of the last render).
package main

import (
	"context"
	"fmt"
	"html/template"
	"os"
	"strings"
	"time"
)

type Team struct {
	Name  string
	Score int
	First bool
}

type Item struct {
	Title string
	Body  string
}

func champion(first bool) string {
	if first {
		return "champion"
	}
	return ""
}

var std = map[string]*template.Template{
	"bigtable": template.Must(template.New("b").Parse(`<table>{{range .}}<tr>{{range .}}<td>{{.}}</td>{{end}}</tr>{{end}}</table>`)),
	"teams": template.Must(template.New("t").Parse(`<html><head><title>{{.Year}}</title></head><body><h1>CSL {{.Year}}</h1><ul>{{range .Teams}}<li class="{{if .First}}champion{{end}}"><b>{{.Name}}</b>: {{.Score}}</li>{{end}}</ul></body></html>`)),
	"escape": template.Must(template.New("e").Parse(`<ul>{{range .}}<li title="{{.Title}}">{{.Body}}</li>{{end}}</ul>`)),
}

func main() {
	lib, w := os.Args[1], os.Args[2]
	table := make([][]int, 100)
	for i := range table {
		table[i] = make([]int, 100)
		for j := range table[i] {
			table[i][j] = i*100 + j
		}
	}
	teams := []Team{{"Jiangsu", 43, true}, {"Beijing", 27, false}, {"Guangzhou", 22, false}, {"Shandong", 12, false}}
	items := make([]Item, 100)
	for i := range items {
		items[i] = Item{fmt.Sprintf("Item #%d \"quoted\"", i), fmt.Sprintf("Tom & Jerry's <b>show</b> number %d", i)}
	}
	n := 100_000
	switch w {
	case "bigtable":
		n = 2000
	case "teams":
		n = 1_000_000
	}
	ctx := context.Background()
	size := 0
	t0 := time.Now()
	for k := 0; k < n; k++ {
		var b strings.Builder
		var err error
		if lib == "templ" {
			switch w {
			case "bigtable":
				err = Bigtable(table).Render(ctx, &b)
			case "teams":
				err = Teams(2015, teams).Render(ctx, &b)
			default:
				err = Escape(items).Render(ctx, &b)
			}
		} else {
			var data any = items
			switch w {
			case "bigtable":
				data = table
			case "teams":
				data = struct {
					Year  int
					Teams []Team
				}{2015, teams}
			}
			err = std[w].Execute(&b, data)
		}
		if err != nil {
			panic(err)
		}
		size = len(b.String())
	}
	fmt.Printf("%s\t%d\t%.6f\t0\t0\t%d\n", w, n, time.Since(t0).Seconds(), size)
}
