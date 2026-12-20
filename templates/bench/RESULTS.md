# Results

Best of the runs, each engine in a process of its own, one thread. A render returns the page as a string.

## Time per render (ns, lower is better)

| | suraes templates | templ (Go) | html/template (Go) | askama (Rust) | sailfish (Rust) |
|---|---:|---:|---:|---:|---:|
| bigtable: 100 × 100 numbers, 130 KB | 94,787 | 520,700 | 2,583,101 | 31,754 | **13,916** |
| teams: a small page, 239 B | 174 | 981 | 3,421 | 83 | **43** |
| escape: 100 items to escape, 10 KB | 11,819 | 15,833 | 70,728 | 4,164 | **3,616** |

## Renders a second (higher is better)

| | suraes templates | templ (Go) | html/template (Go) | askama (Rust) | sailfish (Rust) |
|---|---:|---:|---:|---:|---:|
| bigtable | 10,550 | 1,920 | 387 | 31,492 | **71,860** |
| teams | 5,750,403 | 1,019,430 | 292,300 | 12,050,661 | **23,283,429** |
| escape | 84,610 | 63,158 | 14,139 | 240,174 | **276,575** |

## Bytes of a render

The escapes differ: suraes and templ write `&#34;` `&#39;` `&amp;` `&lt;` `&gt;`, askama numeric ones for all five (`&#38;` `&#60;` …), sailfish `&quot;` and `&#039;`; so the escape page differs in size.

| | suraes templates | templ (Go) | html/template (Go) | askama (Rust) | sailfish (Rust) |
|---|---:|---:|---:|---:|---:|
| bigtable | 129805 | 129805 | 129805 | 129805 | 129805 |
| teams | 239 | 239 | 239 | 239 | 239 |
| escape | 9789 | 9789 | 9789 | 10189 | 10089 |

## CPU and memory

CPU is user+sys of the whole process over the renders; memory is its peak resident size.

| | suraes templates | templ (Go) | html/template (Go) | askama (Rust) | sailfish (Rust) |
|---|---:|---:|---:|---:|---:|
| CPU per render, bigtable (ns) | 90,000 | 560,000 | 2,680,000 | 30,000 | **10,000** |
| CPU per render, teams (ns) | 170 | 1,070 | 3,530 | 80 | **40** |
| CPU per render, escape (ns) | 11,700 | 18,500 | 76,100 | 4,100 | **3,600** |
| peak memory (MB) | 2.0 | 18.7 | 22.6 | 2.1 | **1.8** |
| binary size (MB) | 0.2 | 8.8 | 8.8 | 0.4 | 0.4 |
