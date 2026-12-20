//! The template workloads of ../README.md for askama and sailfish.
//!
//!     tplbench <askama|sailfish> <workload>
//!
//! Prints one line: name, renders, seconds, 0, 0, check (the bytes of the last render).
use askama::Template;
use sailfish::TemplateOnce;
use std::time::Instant;

#[derive(Clone)]
pub struct Team {
    name: String,
    score: i64,
    first: bool,
}

#[derive(Clone)]
pub struct Item {
    title: String,
    body: String,
}

#[derive(Template)]
#[template(path = "bigtable.html")]
struct AskBig<'a> {
    table: &'a [Vec<i64>],
}

#[derive(Template)]
#[template(path = "teams.html")]
struct AskTeams<'a> {
    year: i64,
    teams: &'a [Team],
}

#[derive(Template)]
#[template(path = "escape.html")]
struct AskEscape<'a> {
    items: &'a [Item],
}

#[derive(TemplateOnce)]
#[template(path = "bigtable.stpl")]
struct SailBig<'a> {
    table: &'a [Vec<i64>],
}

#[derive(TemplateOnce)]
#[template(path = "teams.stpl")]
struct SailTeams<'a> {
    year: i64,
    teams: &'a [Team],
}

#[derive(TemplateOnce)]
#[template(path = "escape.stpl")]
struct SailEscape<'a> {
    items: &'a [Item],
}

fn main() {
    let a: Vec<String> = std::env::args().collect();
    let (lib, w) = (a[1].as_str(), a[2].as_str());
    let table: Vec<Vec<i64>> = (0..100).map(|i| (0..100).map(|j| i * 100 + j).collect()).collect();
    let teams = vec![
        Team { name: "Jiangsu".into(), score: 43, first: true },
        Team { name: "Beijing".into(), score: 27, first: false },
        Team { name: "Guangzhou".into(), score: 22, first: false },
        Team { name: "Shandong".into(), score: 12, first: false },
    ];
    let items: Vec<Item> = (0..100)
        .map(|i| Item {
            title: format!("Item #{i} \"quoted\""),
            body: format!("Tom & Jerry's <b>show</b> number {i}"),
        })
        .collect();
    let n = match w {
        "bigtable" => 2000,
        "teams" => 1_000_000,
        _ => 100_000,
    };
    let mut size = 0;
    let t0 = Instant::now();
    for _ in 0..n {
        let s = match (lib, w) {
            ("askama", "bigtable") => AskBig { table: &table }.render().unwrap(),
            ("askama", "teams") => AskTeams { year: 2015, teams: &teams }.render().unwrap(),
            ("askama", _) => AskEscape { items: &items }.render().unwrap(),
            (_, "bigtable") => SailBig { table: &table }.render_once().unwrap(),
            (_, "teams") => SailTeams { year: 2015, teams: &teams }.render_once().unwrap(),
            _ => SailEscape { items: &items }.render_once().unwrap(),
        };
        size = std::hint::black_box(s).len();
    }
    println!("{w}\t{n}\t{:.6}\t0\t0\t{size}", t0.elapsed().as_secs_f64());
}
