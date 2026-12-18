-- The tables of the benchmarks. bench_rows (100,000 rows) is read by the rows
-- workloads; bench_items is written by insert, batch and load, and truncated by them.
drop table if exists bench_rows;
create table bench_rows (id int not null primary key, name varchar(32) not null, price double not null, ok tinyint(1) not null);
set session cte_max_recursion_depth = 100000;
insert into bench_rows
  with recursive seq (n) as (select 1 union all select n + 1 from seq where n < 100000)
  select n, concat('item ', n), n * 1.5, n % 2 = 0 from seq;
drop table if exists bench_items;
create table bench_items (id int not null, name varchar(32) not null, price double not null, ok tinyint(1) not null);
