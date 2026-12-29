create table authors (
    id bigserial primary key,
    name text not null,
    born integer
);

create table books (
    id bigserial primary key,
    author_id bigint references authors(id),
    title text not null,
    price numeric(8, 2) not null,
    added_at timestamptz not null default now()
);
