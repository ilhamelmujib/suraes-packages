//! The workloads of ../README.md for pulldown-cmark and comrak, GFM features on.
//!
//!     mdbench <engine> <workload>
//!
//! Prints one line: name, renders, seconds, 0, 0, check (the bytes of the last render).
//! MDBENCH_OUT=file writes the last render to that file.
use std::time::Instant;

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let (engine, w) = (args[1].as_str(), args[2].as_str());
    let src = std::fs::read_to_string(format!("data/{w}.md")).unwrap();
    let n = if w == "small" { 1_000_000 } else { 2000 };
    let mut size = 0;
    let mut last = String::new();
    let t0 = Instant::now();
    match engine {
        "pulldown-cmark" => {
            use pulldown_cmark::{html, Options, Parser};
            let opts = Options::ENABLE_TABLES | Options::ENABLE_STRIKETHROUGH | Options::ENABLE_TASKLISTS;
            for _ in 0..n {
                let mut out = String::with_capacity(src.len() * 3 / 2);
                html::push_html(&mut out, Parser::new_ext(&src, opts));
                size = out.len();
                last = out;
            }
        }
        _ => {
            let mut o = comrak::Options::default();
            o.extension.table = true;
            o.extension.strikethrough = true;
            o.extension.autolink = true;
            o.extension.tasklist = true;
            o.render.r#unsafe = true;
            for _ in 0..n {
                last = comrak::markdown_to_html(&src, &o);
                size = last.len();
            }
        }
    }
    let secs = t0.elapsed().as_secs_f64();
    if let Ok(keep) = std::env::var("MDBENCH_OUT") {
        std::fs::write(keep, &last).unwrap();
    }
    println!("{w}\t{n}\t{secs}\t0\t0\t{size}");
}
